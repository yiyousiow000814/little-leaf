// Native QA only: exercise the exact exported Preview through its accessibility UI.
import AppKit
import ApplicationServices
import CoreGraphics
import Foundation

func fail(_ reason: String) -> Never {
    fputs("MAC_QA_SETTINGS_BLOCKED: " + reason + "\n", stderr)
    exit(1)
}
func mark(_ phase: String) { fputs("MAC_QA_AX_PHASE " + phase + "\n", stderr); fflush(stderr) }
let deadline = Date().addingTimeInterval(34)
mark("helper_start")
let args = CommandLine.arguments
let env = ProcessInfo.processInfo.environment
guard env["GITHUB_ACTIONS"] == "true", env["RUNNER_ENVIRONMENT"] == "github-hosted",
      env["RUNNER_OS"] == "macOS", args.count == 3,
      let pid = Int32(args[1]), pid > 1,
      let app = NSRunningApplication(processIdentifier: pid),
      app.bundleIdentifier == "studio.littleleaf.cafe.preview",
      let executable = app.executableURL?.resolvingSymlinksInPath(),
      executable == URL(fileURLWithPath: args[2]).resolvingSymlinksInPath() else {
    fail("not the signed disposable Preview host/process")
}
mark("identity_verified_before_accessibility_trust")
guard AXIsProcessTrusted() else { fail("existing native Accessibility grant not available; no event sent") }
mark("pre_existing_accessibility_trust_verified")
// Apple supports a per-process messaging timeout via the system-wide object.
guard AXUIElementSetMessagingTimeout(AXUIElementCreateSystemWide(),0.35) == .success else {
    fail("could not bound AX messaging")
}
let target = AXUIElementCreateApplication(pid)
mark("ax_target_ready")

func attribute(_ element: AXUIElement, _ key: String) -> CFTypeRef? {
    guard Date() < deadline else { return nil }
    var value: CFTypeRef?
    if AXUIElementCopyAttributeValue(element, key as CFString, &value) != .success { return nil }
    return value
}
func labels(_ element: AXUIElement) -> [String] {
    ["AXTitle","AXDescription","AXHelp","AXValue","AXLabel"].compactMap {
        (attribute(element,$0) as? String)?.trimmingCharacters(in: .whitespacesAndNewlines)
    }
}
func supportsPress(_ element: AXUIElement) -> Bool {
    guard Date() < deadline else { return false }
    var actions: CFArray?
    return AXUIElementCopyActionNames(element,&actions) == .success &&
        ((actions as? [String])?.contains("AXPress") ?? false)
}
func windowElements() -> [AXUIElement] {
    // Query only exact Preview. Bound traversal and refuse ambiguous targets.
    var queue = (attribute(target,"AXWindows") as? [AXUIElement]) ?? []
    var seen = Set<CFHashCode>()
    var out = [AXUIElement]()
    var i = 0
    let windowDeadline = min(Date().addingTimeInterval(3),deadline)
    while i < queue.count && i < 700 && Date() < windowDeadline {
        let node = queue[i]
        i += 1
        if !seen.insert(CFHash(node)).inserted { continue }
        out.append(node)
        if let kids = attribute(node,"AXChildren") as? [AXUIElement] { queue.append(contentsOf: kids.prefix(400)) }
    }
    return out
}
func valuePoint(_ node: AXUIElement, _ key: String) -> CGPoint? {
    guard let raw = attribute(node,key), CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
    let value = unsafeBitCast(raw, to: AXValue.self)
    guard AXValueGetType(value) == .cgPoint else { return nil }
    var point = CGPoint.zero
    return AXValueGetValue(value,.cgPoint,&point) ? point : nil
}
func valueSize(_ node: AXUIElement, _ key: String) -> CGSize? {
    guard let raw = attribute(node,key), CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
    let value = unsafeBitCast(raw,to:AXValue.self)
    guard AXValueGetType(value) == .cgSize else { return nil }
    var size=CGSize.zero
    return AXValueGetValue(value,.cgSize,&size) ? size : nil
}
func frame(_ node: AXUIElement) -> CGRect? {
    guard let p=valuePoint(node,"AXPosition"),let s=valueSize(node,"AXSize"), s.width>0, s.height>0 else {
        return nil
    }
    return CGRect(origin:p,size:s)
}
func front() -> Bool { NSWorkspace.shared.frontmostApplication?.processIdentifier == pid }
func press(_ element: AXUIElement, _ why: String) {
    var owner: pid_t = 0
    guard front(),
          AXUIElementGetPid(element,&owner) == .success, owner == pid,
          AXUIElementPerformAction(element,kAXPressAction as CFString) == .success else {
        fail(why + " AX press did not reach the frontmost exact Preview")
    }
}

mark("before_app_activation")
_ = app.activate(options: [])
mark("after_app_activation")
let untilFocus = Date().addingTimeInterval(5)
while !front() && Date() < untilFocus { Thread.sleep(forTimeInterval:0.15) }
guard front() else { fail("Preview never became the frontmost app") }
mark("preview_frontmost_before_settings_lookup")

var settings: AXUIElement?
let panelDeadline = Date().addingTimeInterval(12)
while Date() < panelDeadline {
    let list = windowElements().filter { node in
        labels(node).contains { $0 == "Settings" || $0.hasPrefix("Settings, unread") } && supportsPress(node)
    }
    if list.count > 1 { fail("ambiguous Settings controls") }
    if let one = list.first { settings = one; break }
    Thread.sleep(forTimeInterval:0.20)
}
guard let settings else { fail("Settings button not exposed in exact app accessibility tree") }
mark("before_settings_press")
press(settings,"Settings")
mark("after_settings_press_before_bgm_lookup")

var bgmButton: AXUIElement?
let audioDeadline = Date().addingTimeInterval(10)
while Date() < audioDeadline {
    let nodes = windowElements()
    let bgm = nodes.filter { labels($0).contains("Background music") }.compactMap(frame)
    let sfx = nodes.filter { labels($0).contains("Sound effects") }.compactMap(frame)
    if bgm.count == 1 && sfx.count == 1 {
        let g=bgm[0], s=sfx[0]
        let picks = nodes.filter { n in
            guard labels(n).contains("On"), supportsPress(n), let b=frame(n) else { return false }
            return b.midX > g.midX && abs(b.midY-g.midY) <= max(7,g.height*0.55) &&
                abs(b.midY-g.midY)+8 < abs(b.midY-s.midY)
        }
        if picks.count > 1 { fail("ambiguous On switches beside the Background music row") }
        if let one=picks.first { bgmButton = one; break }
    }
    Thread.sleep(forTimeInterval:0.20)
}
guard let bgmButton else { fail("could not identify a unique Background music On toggle") }
mark("before_bgm_press")
press(bgmButton,"Background music toggle")
mark("after_bgm_press")
print("MAC_QA_AX_SETTINGS_GESTURE_POSTED") // Not a pass: caller still requires real written setting and cold reopen.
