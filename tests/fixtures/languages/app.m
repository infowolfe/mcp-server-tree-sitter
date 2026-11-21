@interface Root
@end
@interface Greeter : Root
- (int)greet:(int)name;
@end
@implementation Greeter
- (int)greet:(int)name {
    return name;
}
@end
