"""Current action identity and timing; no resource fallback aliases."""
HOLD={'idle':0,'coding':8,'waiting':8,'review':10,'celebrate':10,'failed':10,
      'petting':5,'eating':5,'ball':6,'begging':5,'roll':5,'run':6,'trot':6,'sleep':10,'curious':5}
INTERACTIONS=('petting','eating','ball','begging','roll','run','trot','sleep')
def clip_for(state,direction=1):
    if state in ('run','trot'):return 'run-left' if direction<0 else 'run'
    return 'review' if state=='curious' else state
