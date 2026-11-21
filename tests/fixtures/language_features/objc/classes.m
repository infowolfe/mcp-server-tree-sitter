#define NS_SWIFT_NAME(selector)
#define API_AVAILABLE(args)
#define NS_UNAVAILABLE
#define NS_ENUM(type) type

NS_ENUM(int) code;

API_AVAILABLE(macos(10, 15))
int slot;

NS_SWIFT_NAME(greet:)
int greet_c(int name);

NS_UNAVAILABLE
int retired(int name);

__attribute__((availability(macos, introduced = 10.10))) int available_c(int name);

@protocol Forwarded;

@protocol Rooting
@end

@protocol Printing <Rooting>
- (oneway void)send:(in id)name;
- (void)fill:(out id)name;
- (void)update:(inout id)name;
- (void)copyOf:(bycopy id)name;
- (void)ref:(byref id)name;
@required
- (int)requiredGreet:(int)name;
@optional
- (int)optionalGreet:(int)name;
@end

@class Box;

@class Box<Item>;

@interface Root
- (int)requiredGreet:(int)name;
@end

@compatibility_alias Alias Root;

@interface Root (Extra)
- (int)extra:(int)name;
@end

@interface Box<Item : id> : Root {
@public
    int count;
@protected
    int guarded;
@private
    int hidden;
@package
    int packaged;
    _Atomic (int) flag;
}
@property (nonatomic, assign) int count;
@property (class, readonly) int shared;
+ (id)make;
+ (int)countOf:(Item)item;
- (int)greet:(int)name;
- (int)greet:(int)name with:(int)other;
- (Item)item;
- (id<Printing>)printing;
@end

@implementation Root
- (int)requiredGreet:(int)name {
    return name;
}
@end

@implementation Root (Extra)
- (int)extra:(int)name {
    return name;
}
@end

@implementation Box
@synthesize count = count;
@dynamic shared;

+ (id)make {
    return 0;
}

+ (int)countOf:(id)item {
    return item == 0 ? 0 : 1;
}

- (int)greet:(int)name {
    return name;
}

- (int)greet:(int)name with:(int)other {
    return name + other;
}

- (id)item {
    return 0;
}

- (id<Printing>)printing {
    return 0;
}
@end
