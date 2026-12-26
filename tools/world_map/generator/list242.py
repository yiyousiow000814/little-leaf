# little shops that stood on the rails of the elevated line are gone
n0=len(BL);BL[:]=[b for b in BL if '高架桥下的小店' not in str(b.get('use'))];print('shops on rails',n0-len(BL))
