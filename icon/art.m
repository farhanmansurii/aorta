// Draws Aorta's icon, and a wallpaper and a cover for the pictures of the README. art icon.png wall.png cover.png
#import <AppKit/AppKit.h>
static NSColor *c(int h, double a) { return [NSColor colorWithSRGBRed:(h>>16&255)/255. green:(h>>8&255)/255. blue:(h&255)/255. alpha:a]; }
static void save(int w, int h, const char *to, void (^draw)(CGContextRef)) {
  NSBitmapImageRep *r = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:w pixelsHigh:h bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
  r = [r bitmapImageRepByRetaggingWithColorSpace:NSColorSpace.sRGBColorSpace];
  NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:r]; draw(NSGraphicsContext.currentContext.CGContext);
  [[r representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:@(to) atomically:YES];
}
static NSBezierPath *box(double x, double y, double w, double h, double r) {
  CALayer *l = CALayer.layer; (void)l; return [NSBezierPath bezierPathWithRoundedRect:NSMakeRect(x,y,w,h) xRadius:r yRadius:r]; }
static void glow(double x, double y, double r, NSColor *k) { [[[NSGradient alloc] initWithStartingColor:k endingColor:[k colorWithAlphaComponent:0]] drawFromCenter:NSMakePoint(x,y) radius:0 toCenter:NSMakePoint(x,y) radius:r options:0]; }
static void shade(double blur, double down, double a) { NSShadow *s = NSShadow.new; s.shadowBlurRadius = blur; s.shadowOffset = NSMakeSize(0,-down); s.shadowColor = c(0x2a0010,a); [s set]; }
int main(int n, char **v) { @autoreleasepool {
  save(1024,1024,v[1],^(CGContextRef g){
    NSBezierPath *p = box(100,100,824,824,186);
    [NSGraphicsContext saveGraphicsState]; shade(28,12,.35); [c(0xd0213f,1) set]; [p fill]; [NSGraphicsContext restoreGraphicsState];
    [NSGraphicsContext saveGraphicsState]; [p addClip];
    [[[NSGradient alloc] initWithColors:@[c(0x7d0a2c,1), c(0xd81e41,1), c(0xff6a5b,1)]] drawInRect:NSMakeRect(100,100,824,824) angle:62];
    glow(760,860,460,c(0xffc09a,.45));
    // The window behind, as glass.
    NSBezierPath *b = box(236,440,440,330,72); [c(0xffffff,.26) set]; [b fill]; [c(0xffffff,.5) set]; b.lineWidth = 5; [b stroke];
    // The window in front.
    [NSGraphicsContext saveGraphicsState]; shade(46,18,.42); [c(0xffffff,1) set]; NSBezierPath *f = box(348,254,440,330,72); [f fill]; [NSGraphicsContext restoreGraphicsState];
    [[[NSGradient alloc] initWithStartingColor:c(0xffe6e4,1) endingColor:c(0xffffff,1)] drawInBezierPath:f angle:90];
    // A pulse on it.
    NSBezierPath *l = NSBezierPath.bezierPath; double xs[] = {404,488,526,588,632,664,732}, ys[] = {419,419,474,344,452,419,419};
    [l moveToPoint:NSMakePoint(xs[0],ys[0])]; for (int i=1;i<7;i++) [l lineToPoint:NSMakePoint(xs[i],ys[i])];
    l.lineWidth = 27; l.lineCapStyle = NSLineCapStyleRound; l.lineJoinStyle = NSLineJoinStyleRound; [c(0xd81e41,1) set]; [l stroke];
    [NSGraphicsContext restoreGraphicsState];
    [c(0xffffff,.28) set]; NSBezierPath *e = box(102,102,820,820,184); e.lineWidth = 4; [e stroke];
  });
  save(4096,2304,v[2],^(CGContextRef g){
    [[[NSGradient alloc] initWithColors:@[c(0x120a2e,1), c(0x3a1466,1), c(0xa81f57,1), c(0xff7a4d,1)]] drawInRect:NSMakeRect(0,0,4096,2304) angle:52];
    glow(700,1900,1300,c(0x2d5bff,.75)); glow(3300,700,1400,c(0xffb25e,.6)); glow(2050,1050,1000,c(0xff3d77,.55)); glow(2900,2000,1000,c(0x7b3cff,.6));
    for (int i=0;i<9;i++) { NSBezierPath *w = NSBezierPath.bezierPath; double y = 250+i*150; [w moveToPoint:NSMakePoint(-50,y)]; [w curveToPoint:NSMakePoint(4150,y+520-i*30) controlPoint1:NSMakePoint(1300,y+900) controlPoint2:NSMakePoint(2700,y-700)]; w.lineWidth = 90-i*6; [c(0xffffff,.05) set]; [w stroke]; }
  });
  save(256,256,v[3],^(CGContextRef g){
    [[[NSGradient alloc] initWithColors:@[c(0x14093a,1), c(0x5a1c8c,1), c(0xff5a6e,1), c(0xffc268,1)]] drawInRect:NSMakeRect(0,0,256,256) angle:-90];
    [c(0xffe9b8,1) set]; [[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(78,62,100,100)] fill];
    for (int i=0;i<6;i++) { [c(0x1b0b3d,1) set]; NSRectFill(NSMakeRect(0,0+i*18,256,14-i*2.2)); }
  });
} return 0; }
