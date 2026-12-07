// Private QA backend. Fixed S16_LE stereo 44.1 kHz, nonblocking clocked discard.
#include <errno.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef struct _snd_pcm snd_pcm_t;
typedef struct _snd_config snd_config_t;
typedef struct _snd_output snd_output_t;
typedef struct _snd_pcm_hw_params snd_pcm_hw_params_t;
typedef struct _snd_pcm_sw_params snd_pcm_sw_params_t;
typedef struct _snd_pcm_chmap snd_pcm_chmap_t;
typedef struct _snd_pcm_chmap_query snd_pcm_chmap_query_t;
typedef struct _snd_pcm_channel_area { void *addr; unsigned int first, step; } snd_pcm_channel_area_t;
typedef unsigned long snd_pcm_uframes_t;
typedef long snd_pcm_sframes_t;
typedef int snd_pcm_stream_t, snd_pcm_state_t, snd_pcm_access_t, snd_pcm_format_t;
#define __ALSA_PCM_EXTERNAL_H
#include "pcm_ioplug.h"

typedef struct {
    snd_pcm_ioplug_t io;
    uint64_t started_ns, written, last_write_ns, max_write_gap_ns;
    unsigned long empty_period_observations;
} paced_t;
static uint64_t ns_now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t) ts.tv_sec * 1000000000 + ts.tv_nsec;
}
static int prepared(snd_pcm_ioplug_t *io) {
    paced_t *p = io->private_data;
    p->started_ns = p->written = p->last_write_ns = p->max_write_gap_ns = 0;
    p->empty_period_observations = 0;
    return 0;
}
static int started(snd_pcm_ioplug_t *io) {
    paced_t *p = io->private_data;
    p->started_ns = ns_now();
    return 0;
}
static int stopped(snd_pcm_ioplug_t *io) {
    (void)io;
    return 0;
}
static snd_pcm_sframes_t ptr(snd_pcm_ioplug_t *io) {
    paced_t *p = io->private_data;
    if (!p->started_ns) return 0;
    uint64_t due = (ns_now() - p->started_ns) * io->rate / 1000000000;
    if (due > p->written + io->period_size) p->empty_period_observations++;
    if (due > p->written) due = p->written;
    return due % io->buffer_size;
}
static snd_pcm_sframes_t transfer(snd_pcm_ioplug_t *io, const snd_pcm_channel_area_t *areas,
                                   snd_pcm_uframes_t offset, snd_pcm_uframes_t count) {
    (void)areas; (void)offset;
    paced_t *p = io->private_data;
    uint64_t t = ns_now();
    if (p->last_write_ns && t - p->last_write_ns > p->max_write_gap_ns)
        p->max_write_gap_ns = t - p->last_write_ns;
    p->last_write_ns = t;
    p->written += count;
    return count;
}
static int closed(snd_pcm_ioplug_t *io) {
    paced_t *p = io->private_data;
    fprintf(stderr, "PACED_PCM written=%lu max_write_gap_ms=%.3f empty_period_observations=%lu\n",
            (unsigned long)p->written, p->max_write_gap_ns / 1000000.0, p->empty_period_observations);
    free(p);
    return 0;
}
static const snd_pcm_ioplug_callback_t cb = {
    .start=started, .stop=stopped, .pointer=ptr, .transfer=transfer, .close=closed, .prepare=prepared
};
__attribute__((visibility("default")))
int _snd_pcm_leafpace_open(snd_pcm_t **pcmp, const char *name,
    snd_config_t *root, snd_config_t *conf, snd_pcm_stream_t stream, int mode) {
    (void)root; (void)conf;
    if (stream != 0) return -EINVAL;
    paced_t *p = calloc(1, sizeof(*p));
    if (!p) return -ENOMEM;
    p->io = (snd_pcm_ioplug_t){.version=SND_PCM_IOPLUG_VERSION,
        .flags=SND_PCM_IOPLUG_FLAG_MONOTONIC, .name="Little Leaf QA paced discard",
        .poll_fd=-1, .callback=&cb, .private_data=p};
    int r = snd_pcm_ioplug_create(&p->io, name, stream, mode);
    if (r < 0) { free(p); return r; }
    const unsigned int rw_interleaved[] = {3}, s16_le[] = {2};
    if ((r=snd_pcm_ioplug_set_param_list(&p->io,SND_PCM_IOPLUG_HW_ACCESS,1,rw_interleaved))<0 ||
        (r=snd_pcm_ioplug_set_param_list(&p->io,SND_PCM_IOPLUG_HW_FORMAT,1,s16_le))<0 ||
        (r=snd_pcm_ioplug_set_param_minmax(&p->io,SND_PCM_IOPLUG_HW_CHANNELS,2,2))<0 ||
        (r=snd_pcm_ioplug_set_param_minmax(&p->io,SND_PCM_IOPLUG_HW_RATE,44100,44100))<0 ||
        (r=snd_pcm_ioplug_set_param_minmax(&p->io,SND_PCM_IOPLUG_HW_PERIOD_BYTES,512,8192))<0 ||
        (r=snd_pcm_ioplug_set_param_minmax(&p->io,SND_PCM_IOPLUG_HW_BUFFER_BYTES,1024,32768))<0 ||
        (r=snd_pcm_ioplug_set_param_minmax(&p->io,SND_PCM_IOPLUG_HW_PERIODS,2,2))<0) {
        snd_pcm_ioplug_delete(&p->io);
        return r;
    }
    *pcmp=p->io.pcm;
    return 0;
}
char __snd_pcm_leafpace_open_dlsym_pcm_001;
