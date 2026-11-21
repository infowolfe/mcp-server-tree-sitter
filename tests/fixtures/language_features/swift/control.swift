func demo(flag: Bool, items: [Int]) async throws {
    var target = 1
    target = 2
    target += 1
    target -= 1
    target *= 2
    target /= 2
    target %= 2
    let chosen = if flag {
        1
    } else {
        2
    }
    let labeled = switch flag {
    case true:
        1
    default:
        0
    }
    loop: for item in items where item > 0 {
        if item == 1 {
            continue loop
        } else if item == 2 {
            break loop
        } else {
            return item
        }
    }
    while flag {
        break
    }
    repeat {
        break
    } while flag
    guard flag else {
        return
    }
    switch items.first {
    case let bound:
        break
    case (let left, let right):
        break
    case is Int:
        break
    case let text as String:
        break
    case .ok(let code):
        break
    case let maybe?:
        break
    case _ where true:
        fallthrough
    default:
        break
    }
    do throws(LoadError) {
        throw LoadError()
    } catch let error as LoadError where true {
        return
    } catch where false {
        return
    } catch {
        return
    }
    if #available(iOS 15, *) {
        return
    } else if #unavailable(macOS 10) {
        return
    }
    for try await item in items {
        return
    }
    _ = chosen
    _ = labeled
}
