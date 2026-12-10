"""Pet pixels are user-scaled; text pixels independently follow display DPI."""
def metrics(pet_scale,ui_scale):
    title_y=284*pet_scale+max(21*pet_scale,16*ui_scale)
    detail_y=title_y+max(25*pet_scale,20*ui_scale)
    return {'size':(round(max(340*pet_scale,260*ui_scale)),
                    round(max(350*pet_scale,detail_y+max(20*pet_scale,16*ui_scale)))),
            'title_y':title_y,'detail_y':detail_y}
