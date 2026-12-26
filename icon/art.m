// Draws Aorta's icon, and the wallpaper of the pictures in the README: art icon.png wall.png
#import <AppKit/AppKit.h>
static NSColor *c(int h, double a) { return [NSColor colorWithSRGBRed:(h>>16&255)/255. green:(h>>8&255)/255. blue:(h&255)/255. alpha:a]; }
static void save(int w, int h, const char *to, void (^draw)(CGContextRef)) {
  NSBitmapImageRep *r = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:w pixelsHigh:h bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
  r = [r bitmapImageRepByRetaggingWithColorSpace:NSColorSpace.sRGBColorSpace];
  NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:r]; draw(NSGraphicsContext.currentContext.CGContext);
  [[r representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:@(to) atomically:YES];
}
static NSBezierPath *box(double x, double y, double w, double h, double r) {
  return [NSBezierPath bezierPathWithRoundedRect:NSMakeRect(x,y,w,h) xRadius:r yRadius:r]; }
static void glow(double x, double y, double r, NSColor *k) { [[[NSGradient alloc] initWithStartingColor:k endingColor:[k colorWithAlphaComponent:0]] drawFromCenter:NSMakePoint(x,y) radius:0 toCenter:NSMakePoint(x,y) radius:r options:0]; }
static void shade(double blur, double down, double a) { NSShadow *s = NSShadow.new; s.shadowBlurRadius = blur; s.shadowOffset = NSMakeSize(0,-down); s.shadowColor = c(0x2a0010,a); [s set]; }

/// A tile with macOS's soft corners.
static NSBezierPath *tile(double x, double y, double s) { NSBezierPath *p = NSBezierPath.bezierPath; double a = s/2, n = 5;
  for (int i = 0; i <= 720; i++) { double t = i*M_PI/360, c = cos(t), d = sin(t); NSPoint q = NSMakePoint(x+a+copysign(pow(fabs(c),2/n),c)*a, y+a+copysign(pow(fabs(d),2/n),d)*a); i ? [p lineToPoint:q] : [p moveToPoint:q]; } [p closePath]; return p; }
static void ground(NSColor *low, NSColor *high) {
  NSBezierPath *p = tile(100,100,824); [NSGraphicsContext saveGraphicsState]; shade(22,10,.28); [low set]; [p fill]; [NSGraphicsContext restoreGraphicsState];
  [[[NSGradient alloc] initWithStartingColor:low endingColor:high] drawInBezierPath:p angle:90];
  [NSGraphicsContext saveGraphicsState]; [p addClip]; p.lineWidth = 6; [c(0xffffff,.16) set]; [p stroke]; [NSGraphicsContext restoreGraphicsState]; }
int main(int n, char **v) { @autoreleasepool {
  save(1024,1024,v[1],^(CGContextRef g){
    // Two windows, the chosen one in front.
    ground(c(0x7e2436,1), c(0xb8475a,1));
    NSBezierPath *b = box(252,450,400,292,64); [c(0xffffff,.22) set]; [b fill];
    [NSGraphicsContext saveGraphicsState]; shade(34,14,.30); [c(0xfaf3f2,1) set]; [box(372,282,400,292,64) fill]; [NSGraphicsContext restoreGraphicsState];
  });
  save(4096,2304,v[2],^(CGContextRef g){ // dusk, quiet
    [[[NSGradient alloc] initWithColors:@[c(0x1c2230,1), c(0x34405a,1), c(0x7b7f98,1), c(0xc9aaa4,1)]] drawInRect:NSMakeRect(0,0,4096,2304) angle:64];
    glow(3200,500,1500,c(0xe0b7a0,.35)); glow(900,1900,1500,c(0x55698f,.5));
  });
} return 0; }
