@interface NSNumber
+ (NSNumber *)numberWithInt:(int)value;
@end

@interface NSString
@end

@interface NSArray
+ (NSArray *)arrayWithObjects:(const id *)objects count:(int)count;
@end

@interface NSDictionary
+ (NSDictionary *)dictionaryWithObjects:(const id *)objects
                                 forKeys:(const id *)keys
                                   count:(int)count;
@end

typedef __builtin_va_list local_list;
#define va_arg(ap, type) __builtin_va_arg(ap, type)

@interface Root
+ (id)make;
+ (Class)class;
- (id)greet:(int)name;
- (int)apply:(id)name;
@end

@interface Box<Item : id> : Root
+ (int)count;
@end

@implementation Root
+ (id)make {
    return 0;
}

- (id)greet:(int)name {
    id made = [self greet:name];
    id nested = [[self class] make];
    int generic = [Box<Root *> count];
    int (^block)(int) = ^int(int value) {
        return value;
    };
    int blocked = block(name);
    int abstract_size = sizeof(int (^)(int));
    id row = @[ @1, @(name) ];
    id table = @{@"k" : @1};
    id boxed = @(name);
    SEL sel = @selector(greet:);
    const char *encoded = @encode(int);
    (void)made;
    (void)nested;
    (void)row;
    (void)table;
    (void)boxed;
    (void)sel;
    (void)encoded;
    (void)generic;
    (void)abstract_size;
    if (@available(macos 10.15, *)) {
        return made;
    }
    return blocked == 0 ? 0 : made;
}

- (int)apply:(id)name {
    @try {
        @throw name;
    } @catch (id err) {
        return 0;
    } @finally {
    }
    return 1;
}

- (int)walk:(id)items lock:(id)lock list:(local_list)args {
    @autoreleasepool {
        @synchronized(lock) {
            for (id item in items) {
                (void)item;
            }
        }
    }
    return va_arg(args, int);
}
@end

@implementation Box
+ (int)count {
    return 1;
}
@end
