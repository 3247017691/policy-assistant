"""Nuclearsafetyslotproductidentification + - Im notsure. (HITL DataLayer).

**Why theslotcheckhas to becoded, not tomodel.**
Model"Do you want toask?"Now its all about thehints.Once weskip, `underwrite_scope` Directly. `underwrite`, 
Thetaboo thats notasked isconsidered."No, Im not.", Theconclusions aredirectly insurable  it is aquestion ofcorrectness, notexperience.
Here it ismadeinto acertaintycalculation

    ProductName ← Textmatching on thelist ofsales.
    Thetaboolist. ← underwrite-scope Interface (perproduct) 5~7 Item)
    Whichone ismissing? ← Whichones of thelistshaventappeared in theusersoriginallanguage.

Itsboth aproduct and ataboo.**Limitedassembly**, So, no need. LLM Extract,purestringmatching,zeromodelcost.

**Productrecognitionfailedwithoutinterruption**, Degraded tooriginaltext theproduct isopen (may saynames not on thelist,
Or just say it."Seriousrisk"Thisgeneralreference) thatspeculativedisruptiononlycreates thewrongoption.
"""
import re
import time
from typing import Any, Dict, List, Optional, Tuple

from config import logger

from .tool import query_scope


SLOT_CONTRADICTIONS = "contraindications"


ST_NO_PRODUCT = "no_product"
ST_NO_SCOPE = "no_scope"
ST_NEED_CONFIRM = "need_confirm"
ST_READY = "ready"
ST_DISABLED = "disabled"
ST_ERROR = "error"


_PRODUCT_CACHE: Dict[str, Any] = {"at": 0.0, "items": []}
_PRODUCT_TTL = 60.0

_PUNCT = re.compile(r"[\s·•\--_,, .,  ()()〈〉[]\[\]:: ;; \..!!??\"']+")




_ALL_CLEAR = re.compile(
    r"(Nothing.|Nothing.|Whatswrong?|Noteven.|Never.|Never.|"
    r"Theres nosuch thingasthese.|No, I dont have any ofthese.|Nosuchdiseases|Nodisease.|Physicalhealth|Nodisease|Noillness.)")



_COMMON_DISEASES = (
    "Highbloodpressure.", "Diabetes", "Highbloodresin", "Highbloodsugar.", "Coronaryheartdisease", "Heartattack.", "Myocardial infarction.",
    "Brain.", "Brainstroke.", "Astroke.", "Hepatic cirrhosis", "Kidneyfailure.", "Urinepoisoning.", "Ace.", "A-minus",
    "Thyroids", "Breast noose.", "LungFestival", "Sorrow.", "Chess.", "Rocks.", "Asthma", "Depression",
)


def _norm(text: Any) -> str:
    """Normalize Go to theblank andmiddleEnglishmarkers,Jean「Health andhealthinsurance1Year)」≈「Healthinsurance.1Year」."""
    return _PUNCT.sub("", str(text or ""))


def list_products(user_token: str = "") -> List[Dict[str, Any]]:
    """Fullproduct onsale (60s Cache.Failed toreturnemptylist, callerpress"Unrecognized"Deal."""
    now = time.time()
    if _PRODUCT_CACHE["items"] and now - _PRODUCT_CACHE["at"] < _PRODUCT_TTL:
        return _PRODUCT_CACHE["items"]
    try:
        from agent.recommend.tool import query_products
        items = query_products(None, None, None, user_token) or []
        _PRODUCT_CACHE["items"] = items
        _PRODUCT_CACHE["at"] = now
        return items
    except Exception as e:
        logger.warn(f"[Subtraction] Thelist ofproductssoldfailed to bedrawn and this time noproductidentification wasmade{e}")
        return _PRODUCT_CACHE["items"] or []


def _core_name(name: str) -> str:
    """Im going to take theyearoff./Themainsubject of theversion ishealthbenefits,seriousillnessinsurance1Year) → Health andsafety."""
    for sep in (" (", "(", "[", "["):
        idx = name.find(sep)
        if idx > 0:
            return name[:idx].strip()
    return (name or "").strip()


def find_product(question: str, products: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Theonlyproduct to beidentified from theusersoriginallanguage.

    Two-tiermatch.Allrequired.**Unique**: 
    ① Thefullproductname (afterintegration)appears in theoriginallanguage → Maximumhit (avoided)「Long-termmedicalcare」Take itaway.「Long-termmedicalcare (20Yearlyversion)」)
    ② Decline tomainname (refer tobox))→ Onlyif it isonly aparagraphunder thesubject,otherwise it isdeemed"Nolist."
    """
    q = _norm(question)
    if not q:
        return None

    exact: List[Tuple[int, Dict[str, Any]]] = []
    for item in products:
        name = str(item.get("insuranceName") or "")
        n = _norm(name)
        if n and n in q:
            exact.append((len(n), item))
    if exact:
        exact.sort(key=lambda x: -x[0])
        if len(exact) == 1 or exact[0][0] > exact[1][0]:
            return exact[0][1]
        return None

    groups: Dict[str, List[Dict[str, Any]]] = {}
    for item in products:
        core = _norm(_core_name(str(item.get("insuranceName") or "")))
        if core and core in q:
            groups.setdefault(core, []).append(item)
    if len(groups) == 1:
        group = list(groups.values())[0]
        if len(group) == 1:
            return group[0]
    return None


def _match_terms(question: str, terms: List[Tuple[str, str]]) -> List[str]:
    """Find thewords in theoriginalwords. (terms = [(code, Chinese)]), Return tolife. code."""
    q = _norm(question)
    hit: List[str] = []
    for code, label in terms:
        n = _norm(label)
        if n and n in q and code not in hit:
            hit.append(code)
    return hit


def _alias_map(raw: Any) -> Dict[str, str]:
    """sickAliases Compatibility dict (Returnreal list of {alias, sickKey} Twoforms."""
    out: Dict[str, str] = {}
    if isinstance(raw, dict):
        for alias, code in raw.items():
            if alias and code:
                out[str(alias)] = str(code)
    elif isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            alias = item.get("alias") or item.get("sickAlias") or item.get("name")
            code = item.get("sickKey") or item.get("code")
            if alias and code:
                out[str(alias)] = str(code)
    return out


def build_slots(question: str, user_token: str = "") -> Dict[str, Any]:
    """
    Calculating thesub-platform. return Get out of here. checkpoint Drop thedisc.).

    Returnstructure
        status      no_product / no_scope / need_confirm / ready / error
        productId   insuranceId (Thesecuritytoolonlyidentifies theprimarykey andcannotpass aname.)
        productName Productname (repeated touser))
        required    [{"key","label"}] Alltaboos on theproduct.
        mentioned   Itsalreadymentioned in theoriginallanguage.)
        unmentioned I need to know.
        extraMentions Diseasesmentioned but not on thedeniallist (use forappeasement ofusers, notparticipation indetermination))
    """
    products = list_products(user_token)
    product = find_product(question, products)
    if not product:
        return {"status": ST_NO_PRODUCT, "question": question}

    pid = str(product.get("id") or "")
    pname = str(product.get("insuranceName") or "")
    if not pid:
        return {"status": ST_NO_PRODUCT, "question": question}

    try:
        data = query_scope([pid], user_token) or {}
    except Exception as e:

        logger.warn(f"[Subtraction] Could notclosetemporaryfolder %s{e}")
        return {"status": ST_ERROR, "productId": pid, "productName": pname,
                "question": question, "message": str(e)}

    target = None
    for item in (data.get("products") or []):
        if str(item.get("insuranceId") or "") == pid:
            target = item
            break
    if target is None and (data.get("products") or []):
        target = data["products"][0]

    required_raw = (target or {}).get("requiredSicks") or []
    covered = bool((target or {}).get("covered"))
    if not covered or not required_raw:

        return {"status": ST_NO_SCOPE, "productId": pid, "productName": pname,
                "question": question,
                "message": str((target or {}).get("message") or "")}

    required = [{"key": str(s.get("sickKey") or ""),
                 "label": str(s.get("sickKeyName") or s.get("sickKey") or "")}
                for s in required_raw if s.get("sickKey")]
    required = [r for r in required if r["key"]]

    aliases = _alias_map(data.get("sickAliases"))
    terms: List[Tuple[str, str]] = [(r["key"], r["label"]) for r in required]
    terms.extend([(code, alias) for alias, code in aliases.items()])

    mentioned = _match_terms(question, terms)
    mentioned = [m for m in mentioned if m in {r["key"] for r in required}]


    required_keys = {r["key"] for r in required}
    required_labels = {_norm(r["label"]) for r in required}
    dict_terms: List[Tuple[str, str]] = [
        (str(d.get("sickKey") or ""), str(d.get("sickKeyName") or ""))
        for d in (data.get("sickDictionary") or []) if d.get("sickKey")
    ]
    dict_terms.extend([(code, alias) for alias, code in aliases.items()])
    extra_codes = [c for c in _match_terms(question, dict_terms) if c not in required_keys]

    label_of = {str(d.get("sickKey") or ""): str(d.get("sickKeyName") or "")
                for d in (data.get("sickDictionary") or [])}
    label_of.update({code: alias for alias, code in aliases.items()})
    extra_mentions = [label_of.get(c, c) for c in extra_codes]




    mentioned_labels = {_norm(r["label"]) for r in required if r["key"] in mentioned}
    mentioned_labels.update(_norm(a) for a, c in aliases.items() if c in mentioned)
    qn = _norm(question)
    for word in _COMMON_DISEASES:
        if _norm(word) in qn and _norm(word) not in required_labels \
                and _norm(word) not in mentioned_labels:
            extra_mentions.append(word)
    extra_mentions = list(dict.fromkeys(extra_mentions))

    unmentioned = [r for r in required if r["key"] not in mentioned]
    excluded: List[str] = []


    if not mentioned and _ALL_CLEAR.search(qn):
        unmentioned = []
    elif mentioned and _ALL_CLEAR.search(qn) and len(mentioned) < len(required):

        excluded = [r["key"] for r in required if r["key"] not in mentioned]
        unmentioned = []

    return {
        "status": ST_NEED_CONFIRM if unmentioned else ST_READY,
        "productId": pid,
        "productName": pname,
        "required": required,
        "mentioned": mentioned,
        "unmentioned": unmentioned,
        "excluded": excluded,
        "confirmed": mentioned,
        "extraMentions": extra_mentions,
        "message": str((target or {}).get("message") or ""),
        "question": question,
    }


def build_hitl_payload(slots: Dict[str, Any]) -> Dict[str, Any]:
    """Slot → Frontendconfirmation ofstructuredload ofcards (interrupt Its... value, Itllfall in. checkpoint)."""
    unmentioned = slots.get("unmentioned") or []
    pname = slots.get("productName") or "Theproduct"
    extra = slots.get("extraMentions") or []

    desc = "Thefollowingdiseases「Im notsureif Imsick.」, Pleaseconfirmwhethertreatmenthasbeendiagnosedor isbeingadministered for alongperiod oftwoyears"
    if extra:
        desc = (f"Youmentioned it.「{', '.join(extra)}」No, Im not.{pname}Thedenial ofinsurance is notsubject toconclusions."
                "Thefollowingalsoneeds to beidentified (i.e.denied)): ")

    return {
        "slot": SLOT_CONTRADICTIONS,
        "type": "multi",
        "title": "Healthconfirmation",
        "productName": pname,
        "productId": slots.get("productId"),
        "desc": desc,
        "options": [{"key": o["key"], "label": o["label"]} for o in unmentioned],
        "allowNone": True,
        "noneLabel": "None of that.",
        "confirmedNote": ("Confirmed in yourdescription" +
                          ", ".join(_label_of(slots, k) for k in (slots.get("mentioned") or []))
                          ) if slots.get("mentioned") else "",
    }


def _label_of(slots: Dict[str, Any], key: str) -> str:
    for item in (slots.get("required") or []):
        if item.get("key") == key:
            return item.get("label") or key
    return key


def apply_resume(slots: Dict[str, Any], answer: Any) -> Dict[str, Any]:
    """
    Userconfirmationresult → Newslot (statusset) ready).

    answer Twoforms areallowed
      {"slot": ..., "selected": ["disease_03_05"], "none": false}
      {"slot": ..., "selected": []}            # Equal"None of that."
    Allitems notselected areconsidered**Confirmed no.**--This is what this is about
    "No, Ididnt."Itsanexplicitanswer, notanunknownone.
    """
    merged = dict(slots or {})
    data = answer if isinstance(answer, dict) else {}
    selected = [str(x) for x in (data.get("selected") or []) if x]

    unmentioned_keys = [o.get("key") for o in (merged.get("unmentioned") or []) if o.get("key")]
    valid = [k for k in selected if k in unmentioned_keys]

    confirmed = list(dict.fromkeys((merged.get("mentioned") or []) + valid))
    excluded = [k for k in unmentioned_keys if k not in valid]

    merged["confirmed"] = confirmed
    merged["excluded"] = excluded
    merged["contraChecked"] = True
    merged["status"] = ST_READY
    if data.get("none"):
        merged["noneReported"] = True
    return merged


def render_question(original: str, slots: Dict[str, Any]) -> str:
    """
    Thetext of thequestion issent to thenuclearsafetychainafter theslot iscomplete.

    Threeparagraphs ofcertainty aregreaterthan theoriginalproblemproduct (withprimarykeys),diseasealreadyoccurring,diseaseidentifiedas not.
    Themodeldoes notselect aproduct when itadjusts thetool."- Not that Imsaying."Consider it"No, Im not.".
    """
    if not slots or slots.get("status") not in (ST_READY,):
        return original

    confirmed = [_label_of(slots, k) for k in (slots.get("confirmed") or [])]
    excluded = [_label_of(slots, k) for k in (slots.get("excluded") or [])]

    lines = [f"Usersclaim forsecurity{original}",
             f"Nuclear-protectedproducts{slots.get('productName')} (ProductsID {slots.get('productId')}, "
             f"Please, justkeep themoneyunderdirectprotection.)"]
    lines.append("Healthinformation." + (", ".join(confirmed) if confirmed else "None"))
    lines.append("Healthinformation." + (", ".join(excluded) if excluded else "None"))
    lines.append("If theabovehealthinformation is theresult of asystem-by-systemconfirmation,please call thenuclearsafetytooldirectly from theapproveddiseaselist and do notrepeat thequery.")
    return "\n".join(lines)
