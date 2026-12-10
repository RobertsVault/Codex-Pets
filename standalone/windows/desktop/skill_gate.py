"""Exact user utterance grammar. No substring trigger or model-supplied bypass."""
import re
import unicodedata
import ntpath
from urllib.parse import unquote

PETS={'橘宝':'mikan','豆包':'doubao'}
COMMANDS={'出来':'show','出来吧':'show','来陪我':'show','启动':'show',
    '摸摸头':'petting','摸头':'petting','吃东西':'eating','吃饭':'eating',
    '玩球':'ball','撒娇':'begging','打滚':'roll','跑一跑':'run','散步':'trot','睡觉':'sleep',
    '状态':'status','取消动作':'cancel','隐藏':'hide','显示':'show','退出':'exit'}

def parse_utterance(text):
    if not isinstance(text,str) or len(text)>512:raise ValueError('Unsupported invocation')
    text=unicodedata.normalize('NFKC',text).strip().rstrip('。.!！?？')
    # Codex renders an explicit skill mention as a local Markdown link. Only
    # unwrap that leading mention; never extract a command from prose/quotes.
    mention=re.match(r'^\[\$codex-pets\]\(([^()\r\n]+)\)',text)
    if mention:
        target=unquote(mention[1]).replace('/','\\')
        if (any(ord(c)<32 for c in target) or not ntpath.isabs(target)
            or not ntpath.normpath(target).lower().endswith('\\skills\\codex-pets\\skill.md')
            or target.startswith('\\\\') or '://' in mention[1]):
            raise ValueError('Invalid skill mention target')
        text='$codex-pets '+text[mention.end():]
    text=re.sub(r'[\s,，]+','',text)
    explicit=False
    for prefix in ('$codex-pets','使用codex-pets技能','调用codex-pets技能'):
        if text.startswith(prefix):text=text[len(prefix):];explicit=True;break
    for name,pet in PETS.items():
        if text in ('召唤'+name,'呼唤'+name,name+'出来',name+'出来吧',name+'来陪我'):
            return {'pet':pet,'command':'show'}
        # Other interactions require explicit skill invocation.
        if explicit:
            for lead in (name,'让'+name,'请'+name):
                if text.startswith(lead) and text[len(lead):] in COMMANDS:
                    return {'pet':pet,'command':COMMANDS[text[len(lead):]]}
    raise ValueError('Not an approved pet call or explicit skill command')
