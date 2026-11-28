"""Productrecommendations Toollayer (localtools,connectedthroughgateway) policyhub-insurance-app Product Query REST)."""
import json
from typing import Any, Dict, List, Optional

import httpx
from langchain_core.tools import tool

from common import (INSURANCE_APP_PRODUCT_LIST_PATH, INSURANCE_APP_TIMEOUT,
                    PRODUCT_RECOMMEND_LIMIT)
from config import config_manager, logger
from core.upstream import insurance_app_rest_url


TOOL_DESCRIPTION = (
    "Find out whatinsuranceproducts thesystem isselling,return thename of theproduct,return theproductID (Databaseprimarykey,productnumber,classification,"
    "Places ofsale,profiles (withsafeguardsifnecessary)/Responsibility tosafeguard/Insuredage/Waitingperiod/Im stalling.)."
    "Thistoolmust becalled andthenanswered on thebasis of thereturn"
    "① Usersnamedspecificproducts andasked forintroduction/Speech/Evaluation/Comparison (e.g.,「Illintroduce you to thehealthinsurancepolicy.1Year)」"
    "「Whats thisproduct for?」「Whichone is good?」); "
    "② UserAsk「Whats theproduct?」「Recommendedparagraphs」「Whats thetype ofinsurance?」, Or you need tomake aproposal forconfigurationbased on therealproduct."
    "ParameterDescriptionUsersrefer toproductnames keyword -- **Unscrutinizingproductcoreterm**, Forexample, theusersays"
    "「Health andhealthinsurance1Year)」, Pass keyword=「Goodhealth.」Or afullname, not tochangeortranslate theproductname"
    "Reference toriskspecies (heavydisease)/Medical/Accident/Lifeinsurance. category_no; Noconditions arepassedwithout aclearpreference and thedefaultparagraphs aretakendirectly."
    "detail Usually noonespassing ithit. 1~2 Theparagraphreturns theproductdetailsautomatically and thecloselist isreturned when themultiplehitsoccur."
)


_COMMENT_MAX = 120

_COMMENT_DETAIL_MAX = 300

_LIMIT_MAX = 10

_DETAIL_LIMIT_MAX = 3

_DETAIL_AUTO_MAX = 2


_IDENTITY_NOTE = (
    "Markercaliber「ProductsID」Its thedatabaseprimarykey for the Zoom./Nuclearsecurity/Productdetails「Recordnumber」Itsaninsurancecompany."
    "No. Not theprimarykey. Not theproduct.IDUse.Userasks forproductnumberorID,give theproductID; "
    "Thereferencemust bereproducedas it is,withoutadding,deletingor rewriting."
)


_UNIT_TEXT = {"DAY": "Oh, my God.", "WEEK": "Week", "MONTH": "Month", "YEAR": "Year"}

_SAFEGUARD_MAX = 6



def _list_url() -> str:
    path = config_manager.get(INSURANCE_APP_PRODUCT_LIST_PATH,
                              "/product/find-insurance-product")
    return insurance_app_rest_url(path)


def _default_limit() -> int:
    try:
        return int(config_manager.get(PRODUCT_RECOMMEND_LIMIT, 5))
    except (TypeError, ValueError):
        return 5


class UpstreamError(RuntimeError):
    """Upstreaminterfacereturnsnon- 200 Businesscode (e.g.gateway) 22003 Uncertified,service-endanomaly).

    Whyseparate? body["data"], InterfaceReport 22003 Time data Yes null
    → Consider it"Theres nosuchproduct.", Themodeltells theuser."Theres noproduct in thesystem.", It ishighlymisleading.
    """

    def __init__(self, code: Any, msg: str = ""):
        super().__init__(f"code={code} msg={msg}")
        self.code = code
        self.msg = msg


def query_products(keyword: Optional[str] = None,
                   category_no: Optional[int] = None,
                   limit: Optional[int] = None,
                   user_token: str = "") -> List[Dict[str, Any]]:
    """
    Tranquility policyhub-insurance-app productlistinterface,return thelist oforiginalproductdictionarys.

    insuranceState (a)Forced up to theserviceendwithoutforwardtransmission
    user-token Theserviceend isusedonly torestore thetenantcontext and theproductinterfaceitselfdoes notverifylogin.

    NoteProductname is like FuzzyMatch (service-endquerycondition)), 
    Usersays"Health andhealthinsurance1Year)"Callfullnameor"Goodhealth."Its allhit.
    """
    payload: Dict[str, Any] = {}
    if keyword:
        payload["insuranceName"] = keyword
    if category_no is not None:
        payload["categoryNo"] = category_no

    headers = {"user-token": user_token} if user_token else {}
    timeout = float(config_manager.get(INSURANCE_APP_TIMEOUT, 10))
    resp = httpx.post(_list_url(), json=payload, headers=headers,
                      timeout=timeout, trust_env=False)
    resp.raise_for_status()
    body = resp.json()
    if not isinstance(body, dict) or body.get("code") != 200:
        code = body.get("code") if isinstance(body, dict) else None
        msg = body.get("msg") if isinstance(body, dict) else ""
        raise UpstreamError(code, msg or "")
    data = body.get("data")
    return data or []



def _parse_labels(labels_json: Any) -> str:
    """labelsJson Like [{"key":"200- Its amilliondollars.","val":"Designatedprivatehospitals"}] → Chinesestring."""
    if not labels_json:
        return ""
    if isinstance(labels_json, str):
        try:
            labels = json.loads(labels_json)
        except (TypeError, ValueError):
            return labels_json[:_COMMENT_MAX]
    else:
        labels = labels_json
    if not isinstance(labels, list):
        return ""
    parts = []
    for item in labels:
        if isinstance(item, dict):
            key = item.get("key") or ""
            val = item.get("val") or ""
            parts.append(f"{key} ({val})" if val else str(key))
        elif item:
            parts.append(str(item))
    return ", ".join(p for p in parts if p)


def _identity(item: Dict[str, Any]) -> str:
    """Thetwolabels of theproductmust beseparated andcannot beused intermingled.

    id            = tab_insurance PrimaryKey (Snowflake) ID, 19 -Where are you going?/Nuclearsecurity/Only thedeepchain ofdetails isavailable
    publishNumber = Insurancecompanyreportnumber (varchar, Like 123216174617), **NotPrimaryKey**, 
                    Press it. id Chacuhas noproduct.
    Earlyrealization ofoutputonly publishNumber Alsocalled"Numbering", Theresult is that theuser isunable totrace theproductbynumber, and thesecuritypass iswrong. ID.
    """
    pid = item.get("id")
    number = item.get("publishNumber")
    parts = []
    parts.append(f"ProductsID {pid}" if pid not in (None, "") else "ProductsID Missing")
    parts.append(f"Recordnumber {number}" if number not in (None, "") else "RecordnumberNone")
    return ", ".join(parts)


def _brief(item: Dict[str, Any]) -> str:
    """Single-soldierproducts → Aline oftightdescriptions."""
    name = item.get("insuranceName") or "UnnamedProducts"
    identity = _identity(item)
    category_no = item.get("categoryNo")
    tags = ["Kim."] if str(item.get("goldSelection")) == "0" else []
    if str(item.get("carefree")) == "0":
        tags.append("Youre not gonna gethurt.")
    label_text = _parse_labels(item.get("labelsJson"))
    if label_text:
        tags.append(label_text)
    comment = (item.get("comment") or item.get("remake") or "").strip()
    if len(comment) > _COMMENT_MAX:
        comment = comment[:_COMMENT_MAX] + "..."
    line = f"- {name} ({identity}, Classification {category_no})"
    if tags:
        line += "｜Sellpoint" + ", ".join(tags)
    if comment:
        line += f"｜Briefdescription{comment}"
    return line


def _age_text(item: Dict[str, Any]) -> str:
    """InsuredagetimeStart/timeStartUnit ~ timeEnd/timeEndUnit → 「28Oh, my God. ~ 65Age」."""

    def one(value: Any, unit: Any) -> str:
        if value in (None, ""):
            return ""
        u = str(unit or "").upper()

        return f"{value}Age" if u == "YEAR" else f"{value}{_UNIT_TEXT.get(u, str(unit or ''))}"

    start = one(item.get("timeStart"), item.get("timeStartUnit"))
    end = one(item.get("timeEnd"), item.get("timeEndUnit"))
    if start and end:
        return f"{start} ~ {end}"
    return start or end


def _safeguard_text(value: Any) -> str:
    """Value of theliabilitysafeguardValue Its like {"val":"10-30","name":"Optional10-30Thousand"} Its... JSON String."""
    if isinstance(value, dict):
        return str(value.get("name") or value.get("val") or "")
    text = str(value or "").strip()
    if text.startswith("{"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return str(parsed.get("name") or parsed.get("val") or "")
        except (TypeError, ValueError):
            pass
    return text[:_COMMENT_MAX]


def _plan_lines(plan: Dict[str, Any]) -> List[str]:
    """Individualsafeguardschemes → Programmename/Insurance + List ofsafeguards responsibilities."""
    name = plan.get("palnName") or plan.get("planName") or "Programme"
    price = plan.get("price")
    unit = str(plan.get("priceUnit") or "").upper()
    head = f"  · {name}"
    if price is not None:
        head += f"｜{price} Dollar/{_UNIT_TEXT.get(unit, 'Period')}"
    lines = [head]

    duties = []
    for item in (plan.get("planSafeguardVOs") or [])[:_SAFEGUARD_MAX]:
        key_name = (item.get("safeguardKeyName") or "").strip()
        value = _safeguard_text(item.get("safeguardValue"))
        if key_name:
            duties.append(f"{key_name}: {value}" if value else key_name)
        elif value:
            duties.append(value)
    if duties:
        lines.append("    Responsibility forsafeguards" + "; ".join(duties))
    return lines


def _detail(item: Dict[str, Any]) -> str:
    """Single-soldierproducts → Multi-linedetails (presentation)/Read thescene for)."""
    name = item.get("insuranceName") or "UnnamedProducts"
    category_no = item.get("categoryNo") or "-"
    lines = [f"[{name}]{_identity(item)}, Classification {category_no}"]

    comment = (item.get("comment") or "").strip()
    if len(comment) > _COMMENT_DETAIL_MAX:
        comment = comment[:_COMMENT_DETAIL_MAX] + "..."
    if comment:
        lines.append(f"Briefdescription{comment}")

    remake = (item.get("remake") or "").strip()
    if remake and remake != comment:
        lines.append(f"Oneword for thesale{remake}")

    labels = _parse_labels(item.get("labelsJson"))
    if labels:
        lines.append(f"Soldpointlabel{labels}")

    marks = []
    age = _age_text(item)
    if age:
        marks.append(f"Insuredage {age}")
    waits = item.get("waits")
    if waits not in (None, ""):
        marks.append(f"Waitingperiod {waits} Oh, my God.")
    hesitation = item.get("hesitation")
    if hesitation not in (None, ""):
        marks.append(f"Im stalling. {hesitation} Oh, my God.")
    if marks:
        lines.append("; ".join(marks))

    plans = item.get("insurancePlanVOs") or []
    if plans:
        lines.append("Safeguardsprogrammes")
        for plan in plans[:2]:
            lines.extend(_plan_lines(plan))

    files = item.get("fileVOs") or []
    if files:
        lines.append(f"Annex to theArticles{len(files)} Copies (instructusers to theproductdetailspage))")
    return "\n".join(lines)


def to_readable(items: List[Dict[str, Any]], limit: int,
                keyword: Optional[str], category_no: Optional[int],
                detail: Optional[bool] = None) -> str:
    """ProductList → Text forlargemodels (includinguseconstraints, pre-formationproducts)).

    detail=None Automaticdeterminationhit 1~2 Thetypicalscene is"Introduction to aproduct")Im going to go to thedetails.
    Otherwise, you can take atightlist (recommendedcombination,avoid thecontextexpansion)).
    """
    if not items:
        cond = []
        if keyword:
            cond.append(f"Keywords「{keyword}」")
        if category_no is not None:
            cond.append(f"Classification {category_no}")
        cond_text = ", ".join(cond) if cond else "CurrentFilterConditions"
        return (f"Uncharted{cond_text}Under thesale."
                "Pleaseinform theuser that theproduct is notavailable (orunder thiscondition)), "
                "Do notcreateproductnames,termsorrates agenericsafeguardconfigurationapproach can begivenasanalternativeproposal.")

    shown = items[:limit]
    if detail is None:
        detail = len(shown) <= _DETAIL_AUTO_MAX

    if detail:
        shown = shown[:_DETAIL_LIMIT_MAX]
        lines = [f"Query to {len(items)} Sales ofproducts,below {len(shown)} Paragraph iscompleteinformation"]
        lines.extend(_detail(it) for it in shown)
        lines.append("These are therealproducts of thesystem./Thecomparisonmust bebased on theabove-mentionedfields (responsibility forsafeguards,"
                     "(a) Theage ofinsurancecoverage,waitingperiods,contributions,etc.) and do notsupplementorspeculate on theliability andfigures notgiven"
                     "Specificinsurancecoverage andsettlement aregovernedby theterms and theinsurancepolicyconclusions of theinsurancecompany.")
        lines.append(_IDENTITY_NOTE)
        return "\n".join(lines)

    lines = [f"Query to {len(items)} Sales ofproducts,asfollows {len(shown)} Paragraph"]
    lines.extend(_brief(it) for it in shown)
    lines.append("Thename andplace ofsale are theonlyones that can beused for therecommendation."
                 "Specificguarantees,rates,exemptionclauses arebased onproductdetailspages andterms, and nofigures areassumed."
                 "Ifusers want to knowmore aboutone oftheseparagraphs, they canuse theproductname to call thistoolagain fordetails.")
    lines.append(_IDENTITY_NOTE)
    return "\n".join(lines)




def build_product_search_tool(user_token: str = ""):
    """
    Construct aproductquerytool tobind thecurrentloginuser.

    Thetools arefilled inby alargemodel.user_token Captured inclosedpackages (models areinvisible,unmistakable)), 
    And thesecuritytoolsput user_token Put it on. provider Side-by-sidethinking.
    """

    @tool(description=TOOL_DESCRIPTION)
    def product_search(keyword: Optional[str] = None,
                       category_no: Optional[int] = None,
                       limit: Optional[int] = None,
                       detail: Optional[bool] = None) -> str:
        """Thesystem isbeingconsulted for thesale ofinsuranceproducts."""
        try:
            expect = int(limit) if limit is not None else _default_limit()
        except (TypeError, ValueError):
            expect = _default_limit()
        expect = max(1, min(expect, _LIMIT_MAX))

        cat = None
        if category_no is not None:
            try:
                cat = int(category_no)
            except (TypeError, ValueError):
                cat = None


        if isinstance(detail, str):
            detail = detail.strip().lower() in ("1", "true", "yes", "y")

        logger.info(f"[Producttools] Queryproducts keyword={keyword} category_no={cat} "
                    f"limit={expect} detail={detail}")
        try:
            items = query_products(keyword, cat, expect, user_token)
        except UpstreamError as e:
            logger.error(f"[Producttools] Productqueryinterfaceanomaly{e}")
            if str(e.code) == "22003":
                return ("Theloginstatus is notvalid and theproductcannot beasked for awhile.Pleaseindicate that theuser will re-enter thelogin andtryagain."
                        "Dontintroduceanythingbymemory.")
            return (f"Productqueryservicereturnsabnormality (microcode) {e.code}), Thelist ofproducts insale is notavailable for the timebeing."
                    "Pleaseindicate that theuser will nottryagainat alaterdate and will notcreate aname,clauseorrate for theproduct.")
        except Exception as e:
            logger.error(f"[Producttools] Productqueryservice callfailed{e}")
            return ("Productqueryservices are notavailable and are notavailable for the timebeing toobtain alist ofproducts in theprocess ofsale."
                    "Pleasegive theidea of acommonsafeguardconfiguration andsuggest that theusershouldtryagainlaterwithoutcreating aproductname.")
        logger.info(f"[Producttools] Hit. {len(items)} Table 2")
        return to_readable(items, expect, keyword, cat, detail)

    return product_search



class ProductToolProvider:
    """
    Source ofproducttoolsabstractcurrentlyonlylocallyachieved (REST); 
    Iflater MCP ormixedsources, withonlynewcategories ofrealization, thehierarchy isstilldependent on get_tools().
    """

    def get_tools(self) -> List[Any]:
        raise NotImplementedError


class LocalProductToolProvider(ProductToolProvider):
    """Locallyachievedhttpx Straight policyhub-insurance-app Product Query REST."""

    def __init__(self, user_token: str = ""):
        self.user_token = user_token or ""

    def get_tools(self) -> List[Any]:
        return [build_product_search_tool(self.user_token)]


def get_recommend_tools(user_token: str = "") -> List[Any]:
    """List oftools forproductrecommendation nodes (eachrequest tobuild, with thecurrentloginuser))."""
    return LocalProductToolProvider(user_token).get_tools()
