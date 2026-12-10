"""All visible companion text; state identifiers remain language-neutral."""
STATE_LABELS={
 'zh':{'idle':'待机陪伴','coding':'任务处理中','waiting':'等待输入／批准','review':'检查结果',
       'celebrate':'完成啦','failed':'遇到问题','petting':'摸摸头','eating':'吃点零食','ball':'一起玩球',
       'begging':'握个爪','roll':'摸摸肚皮','run':'奔跑','trot':'散步','sleep':'睡觉充电','curious':'思考一下'},
 'en':{'idle':'Idle','coding':'Working','waiting':'Awaiting input / approval','review':'Reviewing results',
       'celebrate':'All done!','failed':'Something went wrong','petting':'Head pats','eating':'Snack time','ball':'Play ball',
       'begging':'Shake paws','roll':'Belly rubs','run':'Running','trot':'Walking','sleep':'Sleeping','curious':'Thinking'}
}
TEXT={
 'zh':{'load_failed':'这次互动未能准备好，请重试','switch_failed':'这次切换未能完成，请重试','actions':'互动动作','sound':'宠物声音','options':'设置','launcher':'打开启动面板','switch_pet':'切换宠物','already_running':'这只宠物已在当前宿主运行。','name_mikan':'橘宝 Mikan','name_doubao':'豆包 Doubao','window':'{name} · 桌面伙伴',
       'minimum':'{name}（至少 {seconds} 秒）','demo_menu':'手动切换状态（暂停任务跟随）',
       'follow':'跟随 Codex 任务','roam':'空闲时自动散步','topmost':'始终置顶','gaze':'视线跟随鼠标','size':'显示大小',
       'reset':'清除任务／解除卡住状态','exit':'退出','language':'语言 / Language',
       'hint':'右键打开互动菜单','busy':'任务优先，结束或解除等待后再来玩',
       'result_first':'先展示任务结果，稍后再来玩','demo_notice':'手动模式；右键可恢复任务跟随',
       'follow_on':'已恢复任务跟随','follow_off':'已暂停任务跟随','reset_notice':'已清除当前任务状态',
       'waiting_suffix':' · 持续等待','working_suffix':' · 持续展示','countdown':' · {seconds} 秒',
       'follow_status':'任务跟随已开','demo_status':'手动模式','affection':' · 亲密度 {value}'},
 'en':{'load_failed':'Could not prepare this interaction. Try again.','switch_failed':'Could not switch pets. Try again.','actions':'Interactions','sound':'Pet sounds','options':'Settings','launcher':'Open launcher','switch_pet':'Switch pet','already_running':'This pet is already running for this host.','name_mikan':'Mikan','name_doubao':'Doubao','window':'{name} · Desktop companion',
       'minimum':'{name} (at least {seconds}s)','demo_menu':'Choose state (pause task following)',
       'follow':'Follow Codex tasks','roam':'Roam while idle','topmost':'Always on top','gaze':'Look toward pointer','size':'Display size',
       'reset':'Clear tasks / unstick state','exit':'Quit','language':'Language / 语言',
       'hint':'Right-click for interactions','busy':'Task comes first. Let me finish, then we can play!',
       'result_first':'Showing task results. We can play in a moment.',
       'demo_notice':'Manual mode; right-click to resume task following',
       'follow_on':'Task following resumed','follow_off':'Task following paused','reset_notice':'Task state cleared',
       'waiting_suffix':' · waiting','working_suffix':' · active','countdown':' · {seconds}s',
       'follow_status':'Following tasks','demo_status':'Manual mode','affection':' · Bond {value}'}
}

STATE_LABELS['zh-TW']={'idle':'待機陪伴','coding':'工作處理中','waiting':'等待輸入／批准','review':'檢查結果',
 'celebrate':'完成啦','failed':'遇到問題','petting':'摸摸頭','eating':'吃點零食','ball':'一起玩球',
 'begging':'握個爪','roll':'摸摸肚皮','run':'奔跑','trot':'散步','sleep':'睡覺充電','curious':'思考一下'}
TEXT['zh-TW']={
 'load_failed':'這次互動未能準備好，請重試','switch_failed':'這次切換未能完成，請重試',
 'actions':'互動動作','sound':'寵物聲音','options':'設定','launcher':'開啟啟動面板','switch_pet':'切換寵物',
 'already_running':'這隻寵物已在目前的應用程式中執行。','name_mikan':'橘寶 Mikan','name_doubao':'豆包 Doubao',
 'window':'{name} · 桌面夥伴','minimum':'{name}（至少 {seconds} 秒）','demo_menu':'手動切換狀態（暫停工作跟隨）',
 'follow':'跟隨 Codex 工作','roam':'閒置時自動散步','topmost':'一律置頂','gaze':'視線跟隨滑鼠','size':'顯示大小',
 'reset':'清除工作／解除卡住狀態','exit':'結束','language':'語言 / Language','hint':'按右鍵開啟互動選單',
 'busy':'工作優先，結束或解除等待後再來玩','result_first':'先顯示工作結果，稍後再來玩',
 'demo_notice':'手動模式；按右鍵可恢復工作跟隨','follow_on':'已恢復工作跟隨','follow_off':'已暫停工作跟隨',
 'reset_notice':'已清除目前的工作狀態','waiting_suffix':' · 持續等待','working_suffix':' · 持續顯示',
 'countdown':' · {seconds} 秒','follow_status':'工作跟隨已開啟','demo_status':'手動模式','affection':' · 親密度 {value}'}
TEXT['zh'].update({
 'summon_title':'您希望召唤谁？','summon_hint':'选一位小伙伴，陪您一起工作吧。','summon_subtitle':'让一份可爱，陪伴今天的工作',
 'host':'适配程序','remember':'记住我的选择，下次直接召唤','summon_button':'召唤小伙伴','host_missing':'请通过安装程序启用所需的适配。',
 'summon_failed':'暂时没能召唤成功，请重试。','summon_loading':'小伙伴正在赶来……','summon_timeout':'还没有收到启动确认，请检查后重试。',
 'hooks_updated':'Codex：任务跟随配置已更新；启用后请在客户端审阅并信任。','operation_failed':'无法完成操作，请查看本机宠物日志。'})
TEXT['zh-TW'].update({
 'summon_title':'您希望召喚誰？','summon_hint':'選一位小夥伴，陪您一起工作吧。','summon_subtitle':'讓一份可愛，陪伴今天的工作',
 'host':'適配程式','remember':'記住我的選擇，下次直接召喚','summon_button':'召喚小夥伴','host_missing':'請透過安裝程式啟用所需的適配。',
 'summon_failed':'暫時沒能召喚成功，請重試。','summon_loading':'小夥伴正在趕來……','summon_timeout':'尚未收到啟動確認，請檢查後重試。',
 'hooks_updated':'Codex：工作跟隨設定已更新；啟用後請在用戶端審閱並信任。','operation_failed':'無法完成操作，請查看本機寵物記錄。'})
TEXT['en'].update({
 'summon_title':'Who would you like to summon?','summon_hint':'Choose a little friend to keep you company.',
 'summon_subtitle':'A little cuteness for your workday','host':'Connect to','remember':'Remember my choice and skip this panel',
 'summon_button':'Summon a friend','host_missing':'Enable this integration using the installer.',
 'summon_failed':'Could not summon your friend. Please try again.','summon_loading':'Your friend is on the way…',
 'summon_timeout':'No launch confirmation yet. Please check and try again.',
 'hooks_updated':'Codex: task following was updated. Review and trust it in your client after enabling.',
 'operation_failed':'Could not complete this operation. Check the local pet log.'})

def tr(language,key,**values):
    language=language if language in TEXT else 'zh'
    if key.startswith('state_'):return STATE_LABELS[language][key[6:]]
    from context import current
    return TEXT[language][key].format(**values).replace('Codex',current.name)
