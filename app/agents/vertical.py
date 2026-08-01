def crop_filter(strategy,width=1080,height=1920,focal_point=None):
    focal_point=focal_point or {'x':0.5,'y':0.45}
    if strategy=='blurred_background': return f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},boxblur=20:1"
    if strategy=='left_biased': return f"crop=ih*9/16:ih:0:0,scale={width}:{height}"
    if strategy=='right_biased': return f"crop=ih*9/16:ih:iw-ih*9/16:0,scale={width}:{height}"
    if strategy=='top_biased': return f"crop=iw:iw*16/9:0:0,scale={width}:{height}"
    if strategy=='bottom_biased': return f"crop=iw:iw*16/9:0:ih-iw*16/9,scale={width}:{height}"
    if strategy=='manual_focal_point': return f"crop=ih*9/16:ih:max(0,min(iw-ih*9/16,iw*{focal_point['x']}-ih*9/32)):0,scale={width}:{height}"
    if strategy=='animated_crop': return f"crop=ih*9/16:ih:'(iw-ih*9/16)*t/5':0,scale={width}:{height}"
    if strategy=='split_screen': return f"scale={width}:{height//2}:force_original_aspect_ratio=decrease,pad={width}:{height}:0:(oh-ih)/2"
    if strategy=='picture_in_picture': return f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    return f"crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale={width}:{height}"
