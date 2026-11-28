"""SmartNuclearSecurity -ToolLevel.

Tools tomodelsonlyexposed「Productname + Name ofdisease」, Both of them have to besolvedlocally. ID / Coded re-transmitengine
  - ProductName → ProductsID: URule DecisionseriesbyproductIDHard-codedtaboolist,constant label And Courge.
    Productnamehasbeendrifted (e.g.「Health andhealthinsurance20/30Year)」vs「 (Por20Year)」), Thenamemust not bemissed
  - Diseasename → DiseasecodeURule Its... sickKey - Yeah, right. disease_03_05 Thistype ofcode, notChinese.
Theexport isdetermined to behttp (REST volumeinterface)or mcp (policyhub-insurance-app Embedded MCP Server).

Thetools aretwolayers.「- Youre gonna get alittlemoreinformation, andthen youre gonna get alittlemoreconclusions.」: 
  - underwrite_scope: Products → Thelist ofdiseases withwhich theproductsuffers isdenied. 5~7 Its adisease.
    Take thislist andask thequestion, Auserdoes not have to think about what toreport
  - underwrite: Products + Diseases → Conclusion onparagraph-by-sectionsafeguards.
"""
import json
from typing import Any, Callable, Dict, List, Optional, Tuple

import httpx
from langchain_core.tools import tool

from common import (INSURANCE_APP_SICK_SEARCH_PATH, INSURANCE_APP_TIMEOUT,
                    INSURANCE_APP_UNDERWRITE_BATCH_PATH,
                    INSURANCE_APP_UNDERWRITE_SCOPE_PATH, MCP_UNDERWRITE_URL,
                    UNDERWRITE_TOOL_PROVIDER)
from config import config_manager, logger
from core.upstream import insurance_app_rest_url
from util.LoopRunner import LoopRunner


_PRODUCT_CANDIDATE_MAX = 8




_SICK_DICT: Dict[str, str] = {}



_SICK_ALIAS: Dict[str, str] = {}

TOOL_DESCRIPTION = (
    "Healthnotification of asingleormultipleinsuranceproduct isgiven to thenuclearinsurance and therespectivefindings of thenuclearinsurance foreachproduct arereturned."
    "Parameters arepassedonly on theuser  sname of theproduct anddisease (inChineseonly), and noproduct isrequiredIDOrdiseasecode, theinternals areautomatically deciphered."
    "Meaning ofconclusionPASS (b)NormalcoverageREJECT Theproduct isdeniedinsuranceNOT_REQUIRED Theproductdoes notrequirenotification of thedisease"
    "NOT_COVERED Theproduct is notequipped withsmartnuclearsafeguards, andrequiresartificialsafeguards (do not take themaspasses)); UNKNOWN Theruleengine isabnormal."
    "Healthinformationrangesvary fromproduct toproduct, and thesamediseasemay not beconsistent with theconclusions ofdifferentproducts."
    "Theuser wasonlycalledafter it wasconfirmed that thediseasehad notbeenmissed thefirst-referralscopetool wasasked about theproductstaboolist, and theuser wasasked about it."
    "Theuserclearlyindicates thatnone of thediseases on thelist isavailable topass thelist ofdiseases (foruninformeddiseases))."
)

SCOPE_TOOL_DESCRIPTION = (
    "Queryhealthinformation on theproductreturn to theproduct「Im notsureif Imsick.」List ofdiseases (persection) 5~7 Item)."
    "After theuserhasdetermined that it isnecessary tosecure acertainproduct, hethenpulls thetool to thelist andasks theuser for asinglemedicalcondition that he did notmention, but that is on thelist."
    "When youreclear, you canadjust thedetermination of thesecuritytool. Dontskip thisstep ofdirectnuclearsecurity,whichusersoftenonly say about what they think about."
    "Thesame can besaid formissingdiseases."
)

_RESULT_LABEL = {
    "PASS": "PASS (Itscovered.)",
    "REJECT": "REJECT (Refusal ofprotection)",
    "NOT_REQUIRED": "NOT_REQUIRED (Theproductdoes notrequirenotification of thedisease,which isconsidered to be insurable.)",
    "NOT_COVERED": "NOT_COVERED (Nosmartsafeguardsrule,manualsafeguardsrequired)",
    "UNKNOWN_DISEASE": "UNKNOWN_DISEASE (Disease notrecognized, notcoveredbysafeguards)",
    "UNKNOWN": "UNKNOWN (Theengine of therule isabnormal. Itneeds to beturned.)",
}


JudgeFn = Callable[[List[str], List[str]], str]




def _rest_url(config_key: str, default_path: str) -> str:
    path = config_manager.get(config_key, default_path)
    return insurance_app_rest_url(path)


def _post(url: str, payload: Dict[str, Any], user_token: str = "") -> Any:
    """
    Harmonization POST: Passage user-token (Gatewaymandatorycheck)return ResponseResult Its... data; 
    trust_env=False -- Theintranetcalls are not goinganywhere. HTTP_PROXY, Otherwise, theagentreturns. 502 Covers therealconnectionfailed.
    """
    headers = {"user-token": user_token} if user_token else {}
    timeout = float(config_manager.get(INSURANCE_APP_TIMEOUT, 10))
    resp = httpx.post(url, json=payload, headers=headers, timeout=timeout, trust_env=False)
    resp.raise_for_status()
    body = resp.json()
    if not isinstance(body, dict):
        raise ValueError(f"Interfacereturnsanunexpectedstructure{str(body)[:200]}")
    code = body.get("code")
    if code not in (None, 200, 0):
        raise ValueError(f"Interfacereturnsanomaly{json.dumps(body, ensure_ascii=False)[:200]}")
    return body.get("data")




def query_scope(insurance_ids: List[str], user_token: str = "") -> Dict[str, Any]:
    """
    CheckproductnotificationrangePOST /seek-advice/underwrite-scope.

    Back {sickDictionary: [{sickKey, sickKeyName}], products: [{insuranceId, insuranceName,
    covered, requiredSicks, message}]}.insuranceIds Only thepathologicaldictionary isreturned whenempty.
    """
    url = _rest_url(INSURANCE_APP_UNDERWRITE_SCOPE_PATH, "/seek-advice/underwrite-scope")
    data = _post(url, {"insuranceIds": insurance_ids or []}, user_token)
    return data if isinstance(data, dict) else {}


def remember_dictionary(items: Any, aliases: Any = None) -> None:
    """Therulebook andaliases arestored on aslow-downbasis fordisease-specificationpurposes."""
    for item in items or []:
        if not isinstance(item, dict):
            continue
        code = item.get("sickKey")
        name = (item.get("sickKeyName") or "").strip()
        if code and name:
            _SICK_DICT[code] = name
    if isinstance(aliases, dict):
        for alias, code in aliases.items():
            if alias and code:
                _SICK_ALIAS[str(alias).strip()] = str(code)


def ensure_dictionary(user_token: str = "") -> Dict[str, str]:
    """Dictionary isdrawnonce from theinsuranceservice whenemptyfailuredoes notinterrupt themainprocess (only theresolutionaccuracydrops))."""
    if _SICK_DICT:
        return _SICK_DICT
    try:
        data = query_scope([], user_token)
        remember_dictionary(data.get("sickDictionary"), data.get("sickAliases"))
    except Exception as e:
        logger.warn(f"[Nuclearsafetytools] Therulecollectiondictionaryfailed topull, anddiseaseresolutionwentonly to thebusinesslibrary{e}")
    return _SICK_DICT


def lookup_by_dictionary(name: str) -> Optional[str]:
    """
    Recheck thedictionarycodebyrulealiases → Full → Two-wayinclusion.

    This is theonlyway to decode when thebusinesslibrarylacks thedisease it iscalled thewatchpriority, and it is theonlyway to decode it.
    Because...「Newcrown.」Such abbreviations are notfull-namedas acontinuum, but not amatch.
    """
    if not name:
        return None
    if name in _SICK_ALIAS:
        return _SICK_ALIAS[name]
    for code, cn in _SICK_DICT.items():
        if cn == name:
            return code
    for code, cn in _SICK_DICT.items():
        if name in cn or cn in name:
            return code
    return None


def format_scope(data: Dict[str, Any]) -> str:
    """Scope ofcommunication → Acompacttext for alargemodel."""
    products = data.get("products") or []
    if not products:
        return "Nohealthnotificationscope for theproducthasbeenidentified,pleaseconfirm that theproductname iscorrect."

    lines: List[str] = []
    manual: List[str] = []
    for item in products:
        name = item.get("insuranceName") or item.get("insuranceId") or "Unknownproduct"
        required = item.get("requiredSicks") or []
        if not item.get("covered") or not required:
            manual.append(name)
            continue
        diseases = ", ".join((s.get("sickKeyName") or s.get("sickKey") or "")
                            for s in required)
        lines.append(f"{name} ({len(required)} Item): {diseases}")

    if not lines:
        return (f"「{', '.join(manual)}」I cant get amessage from thesmartprogram."
                "Pleaseinform theuser that theinsurance ismanual and do notgive the insurableconclusion.")

    text = ["Thefollowingdiseases「Im notsureif Imsick.」, Pleaseclarifyone of thepoints that theuserhas notyetmentioned"]
    text.extend(f"- {line}" for line in lines)
    if manual:
        text.append(f"Inaddition{', '.join(manual)} Withoutaccess tosmartsafeguards,artificialsafeguards arerequired.")
    text.append("Theusercontinues toask theremainingitems when it isonlypartiallyresponding to theillness theuserclearlyindicates thatnone of them is there."
                "Re-profil thesecuritytool andremove thelist ofdiseases.")
    return "\n".join(text)




def resolve_products(names: List[str], user_token: str = "") -> List[Dict[str, str]]:
    """
    Productname (userstatement))→ - Go to thecandidate. [{"id": ..., "name": ...}].

    Reused. query_products (insuranceName Lets go. like Fuzzymatching.Service-endmandatoryonly onboard.).
    """
    from agent.recommend.tool import query_products

    seen: set = set()
    products: List[Dict[str, str]] = []
    for raw in names or []:
        name = (raw or "").strip()
        if not name:
            continue
        items = query_products(name, None, _PRODUCT_CANDIDATE_MAX, user_token) or []
        for item in items:
            pid = str(item.get("id") or "")
            if pid and pid not in seen:
                seen.add(pid)
                products.append({"id": pid, "name": item.get("insuranceName") or ""})
    return products


def resolve_sick_codes(names: List[str],
                       user_token: str = "") -> Tuple[List[str], List[str], List[str]]:
    """
    Name ofdisease → (EncodingList, Standardname forhit, Unrecognizedname).

    sickKeyName At theservicelevel. like, So, theone with theexactsamename,
    Thefirstone thatuses avagueresultwithoutaccess,avoids it.「Highbloodpressure.」Itsblurry.「- Shes gothighbloodpressure.」.
    Pathologicalspecies notfound inbusinesslibraries (rulesset,tab_sick No, likelivercancer,returns therule of ageneral dictionary.
    Otherwise, theyll besentenced todeath.「Notrecognized」, And they arepreciselydenials.
    """
    codes: List[str] = []
    matched: List[str] = []
    unknown: List[str] = []
    url = _rest_url(INSURANCE_APP_SICK_SEARCH_PATH, "/seek-advice/sick-search")

    for raw in names or []:
        name = (raw or "").strip()
        if not name:
            continue
        items = _post(url, {"sickKeyName": name}, user_token) or []
        code = ""
        standard = name
        if items:
            exact = [it for it in items if (it.get("sickKeyName") or "").strip() == name]
            hit = (exact or items)[0]
            code = hit.get("sickKey") or ""
            standard = hit.get("sickKeyName") or name
        if not code:
            code = lookup_by_dictionary(name) or ""
            if not code:
                ensure_dictionary(user_token)
                code = lookup_by_dictionary(name) or ""
        if not code:
            unknown.append(name)
            continue
        if code not in codes:
            codes.append(code)
            matched.append(standard)
    return codes, matched, unknown




def judge_by_http(insurance_ids: List[str], sick_keys: List[str],
                  user_token: str = "") -> List[Dict[str, Any]]:
    """REST Finds thatPOST /seek-advice/underwrite-batch (and MCP Toolsshared service)."""
    url = _rest_url(INSURANCE_APP_UNDERWRITE_BATCH_PATH, "/seek-advice/underwrite-batch")
    data = _post(url, {"insuranceIds": insurance_ids, "sickKeys": sick_keys}, user_token)
    if not isinstance(data, list):
        raise ValueError("Thesecurityinterfacereturnsstructuralanomalies (expectedarrays))")
    return data


def format_result(items: List[Dict[str, Any]], diseases: List[str]) -> str:
    """Conclusions → Acompacttext for alargemodel."""
    if not items:
        return "Nosafeguardsconclusionhasbeenproduced,pleaseconfirm that theproductname iscorrect."
    scope = f"Diseases{', '.join(diseases)}" if diseases else "Nodiseasenotified"
    lines = [f"Co-inspection {len(items)} Table 2 ({scope}): "]
    for index, item in enumerate(items, 1):
        name = item.get("insuranceName") or item.get("insuranceId") or "Unknownproduct"
        label = _RESULT_LABEL.get(item.get("result"), item.get("result") or "UNKNOWN")
        line = f"{index}. {name}: {label}"
        hits = item.get("matchedSicks") or []
        if hits:
            line += f" (Its aban on thehit.{', '.join(hits)})"
        if item.get("message"):
            line += f" -- {item['message']}"
        lines.append(line)
    lines.append("Therange ofhealthinformationvaries fromproduct toproduct, and thesamediseaseconclusionmay not beconsistent.Pleasespecify,paragraphbyparagraph, that it is notcombinedinto asingleconclusion"
                 "NOT_COVERED Productsmay not bedescribedas insurable.")
    return "\n".join(lines)




def build_underwrite_tool(user_token: str = "", judge: Optional[JudgeFn] = None):
    """
    Construct anuclearsecuritytool tobind thecurrentloginuser.

    user_token Captured inclosedpackages (models areinvisible andnon-molecular) foruse inproducts/(b) Revert thetenantcontext when thedisease isretrieved
    judge For theexit, go. REST, MCP provider Injectingremote call.
    """

    @tool(description=TOOL_DESCRIPTION)
    def underwrite(insurance_names: List[str], disease_names: List[str]) -> str:
        """Healthnotification of thespecifiedproducts isprovided."""
        if not insurance_names:
            logger.warn("[Nuclearsafetytools] Noname ofinsuranceproductprovided")
            return ("NEED_PRODUCT: If you have notspecified theinsuranceproducts to beinsured,pleaseconfirmwhichproduct theuserwants tosecure."
                    "Or call theproductquerytoolfirst tolist theproducts in themarket.")

        try:
            products = resolve_products(insurance_names, user_token)
        except Exception as e:
            logger.error(f"[Nuclearsafetytools] Productretrievalfailed{e}")
            return "UNKNOWN: Theproductqueryservice is notavailable for the timebeing and theproductcannot beidentified for the timebeing,please retest itlater."
        if not products:
            return (f"Nomatchfound「{', '.join(insurance_names)}」Thematch is in themarket."
                    "Pleaseconfirm thename of theproductorfirst call theproductquerytool tolist theproduct in theprocess ofsale.")


        names = [n for n in (disease_names or []) if (n or "").strip()]
        if not names:
            logger.info("[Nuclearsafetytools] Userconfirmeduninformeddisease,securedaccording toemptylist ofdiseases")
            try:
                if judge is not None:
                    text = judge([p["id"] for p in products], [])
                else:
                    text = format_result(judge_by_http([p["id"] for p in products], [], user_token), [])
            except Exception as e:
                logger.error(f"[Nuclearsafetytools] Ruleengine callfailed{e}")
                return "UNKNOWN: Thenuclearsecurityservices are notavailable for the timebeing andplease retestorconvert tomanualsafeguardsat alaterstage."
            return "Users haveconfirmed thedisease to beasked forwithoutnotification, andas aresult, thedisease isprotectedby\n" + text

        try:
            codes, matched, unknown = resolve_sick_codes(names, user_token)
        except Exception as e:
            logger.error(f"[Nuclearsafetytools] Diseaseretrievalfailed{e}")
            return "UNKNOWN: Thesicknessretrievalservice is notavailable for the timebeing and is notavailable forprotection,pleasetryagainlater."
        if not codes:
            return (f"Could notclosetemporaryfolder %s「{', '.join(unknown) or ', '.join(names)}」, "
                    "Pleasetryagainafterusingstandarddiseasenames (e.g.hypertension,diabetes).")

        logger.info(f"[Nuclearsafetytools] Products={[p['name'] for p in products]}, Diseasecode={codes}")
        try:
            if judge is not None:
                text = judge([p["id"] for p in products], codes)
            else:
                text = format_result(judge_by_http([p["id"] for p in products], codes, user_token),
                                     matched)
        except Exception as e:
            logger.error(f"[Nuclearsafetytools] Ruleengine callfailed{e}")
            return "UNKNOWN: Thenuclearsecurityservices are notavailable for the timebeing andplease retestorconvert tomanualsafeguardsat alaterstage."

        if unknown:
            text += f"\n (Thefollowingdiseases are notidentified and are notcoveredby thesafeguards{', '.join(unknown)})"
        return text

    return underwrite


def build_underwrite_scope_tool(user_token: str = ""):
    """
    Construct therangetoolProductname → Theproducthas alist ofdiseases that aredeniedinsurance.

    Thisstep is...「Productdriven」Key tosafeguardsrulessetonly foreachproduct 5~7 Disease, anddifferentproductlists,
    Tocross-examinethesepoints, theusers do notmiscalculate thepassagebecause of theomission.
    """

    @tool(description=SCOPE_TOOL_DESCRIPTION)
    def underwrite_scope(insurance_names: List[str]) -> str:
        """Check thelist ofhealth-notificationdiseases of theinsuranceproducts."""
        if not insurance_names:
            return ("NEED_PRODUCT: If you have noinsuranceproducts,pleaseconfirmwhichproduct theuserwants tosecure."
                    "Or call theproductquerytoolfirst tolist theproducts in themarket.")
        try:
            products = resolve_products(insurance_names, user_token)
        except Exception as e:
            logger.error(f"[Scope ofsafeguards] Productretrievalfailed{e}")
            return "UNKNOWN: Theproductqueryservice is notavailable for the timebeing and it is notpossible tocheck thehealthinformationrange."
        if not products:
            return (f"Nomatchfound「{', '.join(insurance_names)}」Thematch is in themarket."
                    "Pleaseconfirm thename of theproductorfirst call theproductquerytool tolist theproduct in theprocess ofsale.")

        try:
            data = query_scope([p["id"] for p in products], user_token)
        except Exception as e:
            logger.error(f"[Scope ofsafeguards] Could notclosetemporaryfolder %s{e}")
            return "UNKNOWN: Thehealthnotificationrangequeryfailed, soplease retestorconvert themanualsecuritylater."
        remember_dictionary(data.get("sickDictionary"), data.get("sickAliases"))
        logger.info(f"[Scope ofsafeguards] Products={[p['name'] for p in products]}, "
                    f"List={[[s.get('sickKeyName') for s in (i.get('requiredSicks') or [])] for i in data.get('products') or []]}")
        return format_scope(data)

    return underwrite_scope



underwrite = build_underwrite_tool()
underwrite_scope = build_underwrite_scope_tool()




def _mcp_text(result: Any) -> str:
    """
    MCP ToolReturnValue → Plaintext.

    langchain-mcp-adapters And back to you, content blocks ([{"type":"text","text":...}]), 
    And... Spring AI SideToolMethodReturn String , andthen you reset thestring. JSON Encodingonce,
    So thetext wasaccompaniedby aquote and aquote. \\n Transpose.Here,strip it. Themodelsees thenormalChineseconclusion.
    """
    if hasattr(result, "content"):
        return _mcp_text(result.content)
    if isinstance(result, list):
        parts = [_mcp_text(b.get("text") if isinstance(b, dict) else b) for b in result]
        return "\n".join(p for p in parts if p)
    text = (result if isinstance(result, str) else str(result)).strip()
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        try:
            decoded = json.loads(text)
        except ValueError:
            return text
        if isinstance(decoded, str):
            return decoded.strip()
    return text


class UnderwriteToolProvider:
    """
    Thesource of thetool isabstract theexternaltoolcompact isfixed「Productname + Name ofdisease」, 
    Differences areonlydetermined forexport -- REST or MCP.Layer (service.py)Onlyrely on get_tools().
    """

    def get_tools(self) -> List[Any]:
        raise NotImplementedError


class HttpUnderwriteToolProvider(UnderwriteToolProvider):
    """Locallyachieved thenotification anddetermination are alllinked to thegateway policyhub-insurance-app REST (Currentform)."""

    def __init__(self, user_token: str = ""):
        self.user_token = user_token or ""

    def get_tools(self) -> List[Any]:
        return [build_underwrite_scope_tool(self.user_token),
                build_underwrite_tool(self.user_token)]


class McpUnderwriteToolProvider(UnderwriteToolProvider):
    """MCP Achieveddecision-making policyhub-insurance-app Embedded MCP Server Itsexposed. underwrite Tools."""

    MCP_SERVER_NAME = "insurance_app"
    REMOTE_TOOL_NAME = "underwrite"

    def __init__(self, user_token: str = ""):
        self.user_token = user_token or ""
        self._remote = None

    def _remote_tool(self):
        if self._remote is None:
            url = config_manager.get(MCP_UNDERWRITE_URL, "http://192.168.12.129:7065/sse")
            from langchain_mcp_adapters.client import MultiServerMCPClient
            client = MultiServerMCPClient({self.MCP_SERVER_NAME: {
                "url": url, "transport": "sse"}})
            try:
                remote_tools = LoopRunner.instance().run(
                    client.get_tools(server_name=self.MCP_SERVER_NAME))
            except Exception as e:
                raise RuntimeError(
                    f"MCP Nuclearsecuritytoolpullfailed ({url}): {e}; "
                    "Pleaseconfirm. policyhub-insurance-app MCP Server Started (see "
                    "docs/mcp-underwrite-server-plan.md), Orput "
                    "underwrite.tool.provider Cut back. http") from e
            remote_names = [getattr(t, "name", "?") for t in remote_tools]
            target = next((t for t in remote_tools
                           if getattr(t, "name", "") == self.REMOTE_TOOL_NAME), None)
            if target is None:
                raise RuntimeError(
                    f"MCP End notfound {self.REMOTE_TOOL_NAME} Tools,remotetools={remote_names}")
            logger.info(f"[Nuclearsafetytools] MCP Client Connected {url}, Remotetool={remote_names}")
            self._remote = target
        return self._remote

    def _judge_mcp(self, insurance_ids: List[str], sick_keys: List[str]) -> str:
        remote = self._remote_tool()
        result = LoopRunner.instance().run(
            remote.ainvoke({"insuranceIds": insurance_ids, "sickKeys": sick_keys}))
        return _mcp_text(result)

    def get_tools(self) -> List[Any]:

        return [build_underwrite_scope_tool(self.user_token),
                build_underwrite_tool(self.user_token, judge=self._judge_mcp)]


def get_underwrite_tools(user_token: str = "") -> List[Any]:
    """
    Currenttoolsource (configurable tocut)Defaultlocal HTTP provider.

    user_token Eachrequest isentered from thelayoutlayer,bound tospecificexamples oftools,avoidingmultipleusers andserializing.
    MCP provider Itsstillstraight. policyhub-insurance-app (Remotetoolwithoutuseridentitywithoutgateway) --
    Itaffects thedecision, not theproduct./Diseaseretrieval. token Completed).
    """
    provider_name = config_manager.get(UNDERWRITE_TOOL_PROVIDER, "http")
    if provider_name == "mcp":
        provider: UnderwriteToolProvider = McpUnderwriteToolProvider(user_token)
    else:
        provider = HttpUnderwriteToolProvider(user_token)
    return provider.get_tools()
