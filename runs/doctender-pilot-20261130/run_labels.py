"""Run Doc Tender's genuine labeling path with only synthetic documents."""
import argparse
import ast
from datetime import date
import datetime
from hashlib import sha256
import json
from json import dumps
from pathlib import Path
import re
from types import SimpleNamespace
import time

import requests

ROOT = Path(__file__).parent
API = "https://api.modelbest.cn/v1/chat/completions"
MODEL = "MiniCPM5-15B-A2.5B"
NAMES = {
    "label_corpus.py": {"STATUS","PROVENANCE","DISC_ROLE","DISC_PHASE","DISC_KIND","EXT",
                        "MAX_MD_CHARS","slugify","build_prompt","_json_slice","label_one",
                        "client_last","doc_date","compose_name"},
    "tender/steps.py": {"label_acceptable"},
}


def project(source):
    fragments = {}
    for name, keys in NAMES.items():
        text = (source/name).read_text()
        snippets = []
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef):
                key = node.name
            elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                key = node.targets[0].id
            else:
                continue
            if key in keys:
                snippets.append(ast.get_source_segment(text,node))
        assert len(snippets)==len(keys), name
        fragments[name] = "\n\n".join(snippets)
    return fragments


class RecordedTransport:
    def __init__(self, directory, redact, retry_json):
        self.directory = directory
        self.redact = redact
        self.retry_json = retry_json

    def post(self, url, *, headers, json, timeout):
        assert url == API and json["model"] == MODEL
        started = time.monotonic()
        response = requests.post(url,headers=headers,json=json,timeout=timeout,allow_redirects=False)
        trace = self.directory/("fallback-transport.json" if self.retry_json else "transport.json")
        try:
            parsed = response.json()
        except ValueError:
            parsed = {"response_text": response.text}
        trace.write_text(self.redact(dumps({
            "status":response.status_code,"seconds":round(time.monotonic()-started,3),
            "request":json,"response":parsed,
        },indent=2))+"\n")
        return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--source",type=Path)
    source.add_argument("--projection",type=Path)
    parser.add_argument("--only")
    parser.add_argument("--no-json-mode",action="store_true")
    args = parser.parse_args()
    from run_suite import KEY, redact
    fragments = (project(args.source) if args.source else json.loads(args.projection.read_text()))
    provenance = {"tested_checkout":"87e533fd2c59d3f10ee308716329be80e4436792",
                  "fragment_sha256":{key:sha256(value.encode()).hexdigest() for key,value in fragments.items()},
                  "model":MODEL,"scope":"offline extraction and real Doc Tender labeling, schema validation, filename composition"}
    (ROOT/"method.json").write_text(json.dumps(provenance,indent=2)+"\n")
    fixture = ROOT/"fixtures"
    key = json.loads((fixture/"answer-key.json").read_text())
    vocab = json.loads((fixture/"vocabulary.json").read_text())
    for index, case in enumerate(key,1):
        if args.only and case["id"]!=args.only:
            continue
        directory=ROOT/"results"/case["id"]
        directory.mkdir(parents=True,exist_ok=True)
        output=directory/("fallback-result.json" if args.no_json_mode else "result.json")
        if output.exists():
            continue
        markdown=(fixture/case["id"]/"extracted.md").read_text()
        meta={"client_name":case["client"],"last_name":case["client"].split()[-1],
              "internal_number":f"SYN-{index:03}","matter_name":case["matter"],
              "display_name":case["filename"],"mime_type":{"txt":"text/plain","docx":"application/vnd.openxmlformats-officedocument.wordprocessingml.document"}.get(case["kind"],"application/pdf")}
        globals_={"requests":RecordedTransport(directory,redact,args.no_json_mode),
                  "json":json,"time":time,"re":re,"date":date,"TODAY":"2026-11-30"}
        exec(compile(fragments["label_corpus.py"],"label_corpus.py","exec"),globals_)
        globals_["lc"]=SimpleNamespace(**{name:globals_[name] for name in ("STATUS","PROVENANCE","DISC_ROLE","DISC_PHASE","DISC_KIND")})
        globals_["datetime"]=datetime
        exec(compile(fragments["tender/steps.py"],"tender/steps.py","exec"),globals_)
        label,err=globals_["label_one"](API,MODEL,KEY,meta,vocab,markdown,120,1,json_mode=not args.no_json_mode)
        safe=label if isinstance(label,dict) else {}
        checks={name:name in safe and safe[name]==want for name,want in case["truth"].items()}
        valid=globals_["label_acceptable"](label)
        party_list=safe.get("parties") or []
        parties={str(p).casefold() for p in party_list} if isinstance(party_list,list) else set()
        filename=globals_["compose_name"](meta,label) if valid else None
        result={"schema_accepted":valid,"checks":checks,"matched_all_core_fields":all(checks.values()),
                "required_parties_found":all(x.casefold() in parties for x in case["parties"]),
                "composed_filename":filename,"label":label,"error":err}
        output.write_text(redact(json.dumps(result,indent=2))+"\n")
        print(case["id"], "schema",valid,"fields",sum(checks.values()),"/",len(checks),
              "parties",result["required_parties_found"],"error",redact(err) if err else None,flush=True)


if __name__=="__main__":
    main()
