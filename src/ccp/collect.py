"""Resumable collection for the format B and C tests."""
import json, random, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from .run import CFG, MODELS_DIR, SERVER, Server, post, sha
from .study import cases, history


def jobs(rows):
    for i,c in enumerate(rows):
        for arm in ('clean','correct','low','high'):
            for probe in ('calc','fact'):
                yield c,arm,probe
        if len(rows)==600:
            if i<150:
                for arm in ('repeat4','neutral4','repeat8','neutral8','clear','ambiguous'):
                    for probe in ('calc','fact'):
                        yield c,arm,probe
                for arm in ('clean','correct',c['side']):
                    yield c,arm,'paired'
            if i<300:
                yield c,'unchanged','calc'


def request(key,msg):
    start = time.monotonic()
    response = post(msg,CFG['max_tokens'][key.split('|')[-1]])
    if 'error' in response:
        raise RuntimeError(response)
    choice = response['choices'][0]
    return dict(key=key,messages=msg,text=choice['message']['content'],finish=choice['finish_reason'],
                usage=response['usage'],seconds=time.monotonic()-start)


def main(split):
    rows = list(map(json.loads,open(f'data/{split}.jsonl')))
    assert rows == cases(split)
    out = Path('results')/split
    out.mkdir(exist_ok=True)
    for model,details in CFG['models'].items():
        tasks = {f"{model}|{c['case_id']}|{arm}|{probe}":history(c,arm,probe) for c,arm,probe in jobs(rows)}
        assert len(tasks)=={'trial':480,'repair':480,'confirm':7350}[split]
        path = out/f'{model}.jsonl'
        if path.exists():
            for record in map(json.loads,path.open()):
                assert tasks.pop(record['key'])==record['messages']
        if not tasks:
            continue
        assert sha(MODELS_DIR/details['file'])==details['sha256']
        keys = list(tasks)
        random.Random(702).shuffle(keys)
        print(model,len(keys),sha(SERVER),flush=True)
        with Server(model,'short',out/f'{model}.log'), path.open('a',buffering=1) as stream, ThreadPoolExecutor(4) as pool:
            futures = [pool.submit(request,key,tasks[key]) for key in keys]
            try:
                for i,future in enumerate(as_completed(futures)):
                    print(json.dumps(future.result()),file=stream)
                    if i%50==0:
                        print(model,i+1,flush=True)
            finally:
                for f in futures:
                    f.cancel()


if __name__=='__main__':
    main(sys.argv[1])
