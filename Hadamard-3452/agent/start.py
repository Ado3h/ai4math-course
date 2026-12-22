from pathlib import Path
import getpass, os, subprocess, sys, urllib.request, urllib.error, json
root=Path(__file__).resolve().parent
os.chdir(root)
cli=[sys.executable,'-X','utf8','-m','moonshine','--home','work/home']
model='deepseek-flash'
url='https://api.deepseek.com'
def run(*args):
    return subprocess.run(cli+list(args)).returncode

def main():
    import shutil
    if run("init"): return 1
    skill=root/"work/home/skills/installed/hadamard-3452"
    skill.mkdir(parents=True, exist_ok=True)
    for name in ("check.py","parameters.csv","SKILL.md"):
        shutil.copy(root/name,skill/name)
    shutil.copy(root.parent/"proof"/"研究07.md",skill/"proof.md")
    import re
    for config in (root/'work/home/config/settings.json',root/'work/home/config.yaml'):
        if not config.exists(): continue
        old=config.read_text(encoding='utf8')
        updated=re.sub(r'(max_(?:model|tool)_rounds"?\s*:\s*)\d+',r'\g<1>20',old)
        if updated!=old:
            config.write_text(updated,encoding='utf8')
    print("H3452 | up to 20 model rounds and 20 tool rounds")
    src=root/'check.py'
    target=root/'work/home/projects/H3452/scratch/enumerate.py'
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        target.write_bytes(src.read_bytes())
    if target.read_bytes()!=src.read_bytes():
        print('脚本与原件不同，已保留现场，请先核对。')
        return 1
    if '--check' in sys.argv:
        assert 'hadamard-3452' in subprocess.check_output(cli+['skills'],encoding='utf8')
        return subprocess.call([sys.executable,'check.py'])
    print('Moonshine | H3452 | DeepSeek | '+model)
    key=os.getenv('DEEPSEEK_API_KEY') or getpass.getpass('粘贴 DeepSeek API Key 后回车（输入隐藏，留空退出）: ').strip()
    if not key: return 0
    req=urllib.request.Request(url+'/models',headers={'Authorization':'Bearer '+key})
    try:
        with urllib.request.urlopen(req,timeout=20) as r:
            if model not in [m.get('id') for m in json.load(r).get('data',[])]: raise ValueError()
    except urllib.error.HTTPError as e:
        print(e.code,{401:'密钥无效或已撤销',403:'请检查项目或模型读取权限',404:'请检查模型是否可用',429:'请检查配额或稍后重试'}.get(e.code,'模型检查失败'))
        return 1
    except (OSError,ValueError):
        print('连接失败，请检查网络、模型权限和密钥格式。')
        return 1
    print('模型读取成功。尚未验证推理额度。')
    if input('输入 Y 启动一轮研究（会向 DeepSeek 发送项目上下文，可能多次调用并计费），其他键退出: ').strip().lower()!='y': return 0
    if run('provider','--target','main','--openai-compatible','--structured-output-format','prompt','--base-url',url,'--model',model,'--api-key-env','DEEPSEEK_API_KEY','--clear-temperature','--no-stream'): return 1
    os.environ['DEEPSEEK_API_KEY']=key
    return run('ask','--mode','research','--project','H3452','--interactive','Use hadamard-3452. Correction superseding prior memory: standard GS uses reversal R and transposes (arXiv:0903.5053 p1); complementary periodic autocorrelations suffice. Do NOT impose skew/moment constraints from gs_direct.py. Review the restricted 4,5,28 single-direction Legendre exclusion in the supplied proof. Do not repeat the excluded search. Check a specific step or propose a distinct family allowing flips in both directions. Cite reproducible evidence, distinguish conjecture and proof, answer in Chinese.')
if __name__=='__main__': sys.exit(main())
