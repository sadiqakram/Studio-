import json,sys
items=json.load(open(sys.argv[1],encoding="utf-8"))
q=" ".join(sys.argv[2:]).casefold()
for x in items:
    if all(t in json.dumps(x,ensure_ascii=False).casefold() for t in q.split()):
        print(x["path"],"|",x["license"],"|",x["source"])
