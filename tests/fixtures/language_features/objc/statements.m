@interface Root
@end

@implementation Root
- (int)greet:(id)items name:(int)name {
    int i = 0;
    if (name) {
        i = 1;
    } else {
        i = 0;
    }
    [[clang::unlikely]] if (name == 0) {
        return i;
    }
    switch (name) {
        case 1 ... 3:
            break;
        case 0:
            i = 0;
            break;
        default:
            i = name;
            break;
    }
    while (name > 0) {
        name--;
        if (name == 0) {
            continue;
        }
        break;
    }
    do {
        i++;
    } while (0);
    for (i = 0; i < name; i++) {
    }
    for (int j = 0; j < name; j += 1) {
        return j;
    }
    for (id item in items) {
        (void)item;
    }
    goto done;
done:
    return i;
}
@end
