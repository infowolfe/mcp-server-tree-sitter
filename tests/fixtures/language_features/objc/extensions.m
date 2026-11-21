struct BridgeBox {
    int name;
} __attribute__((objc_bridge_related(BridgeBox, make:, none)));

@interface Root
- (int)greet:(int)name;
@end

@implementation Root
- (int)greet:(int)name {
    return name;
}
@end
