"""Insurancepolicy / Toollayer (localtools,connectedthroughgateway) policyhub-insurance-app REST).

Datasources (bothbymeans of policyhub-gateway-app `/policyhub-insurance-app/**` StripPrefix=1 → lb://policyhub-insurance-app, 
Upstreamservices user-token Revert UserVO → Get yourIDnumber. → Checkonlydocuments of thepersonasaninsuredperson.): 
    1. `POST /mined/my-warrantys`      Myinsurancepolicy./List ofcontracts (listview))
    2. `POST /mined/detail/{id}`       Individualcontractdetails (contractperspective,parameter isprimarykey) id, Its not acontractnumber.)

Businesscalibre (important)): 
    Item**Noseparatecontractschedule**, "Contracts"Its apolicy. -- `tab_warranty` Thefirstline ofbusiness isboth apolicy and acontract.
    `warrantyNo` That is, thecontractnumber (which isalsodirectlyused when thepayment of the ceremonialdeduction issigned) contractNo Use).
    So... contract_query Participation contract_no and insurance_query Its... warranty_no Thesamefield.
    Thedifference isonly in thevolume ofoutput theformergives thecompletefile of asinglecontract (including thefullcontributionperiod) and thelattergives theoverviewlist.

Twohard-pressedconstraints.): 
    1. body Ithas to bevisible. `{}`.Upstreamdeclarations are notmandatory, but theuserrelationshipkey isused in thefirstline,
       Empty body Itsempty. → Under thecover of a code=53002「Failed toqueryinsurancecontractlist」.
    2. Ithas towork. user-token.Theresult is that theuser of thelogin isalsorequired toobtainIDnumbers.
       Missing token Same thing. 53002 (Not 401), So thewrongfile is to bepressed."LoginStateProblem"Guide.

Twootheroperationalconstraints (no) bug): 
    - Listreturnsonlystatus 0 Obligations / 1 To beeffective / 2 Guaranteed,expired/Refund./(b)Failure toobtainaccess toinsurance
    - Single warranty Its... insuranceJson Yes. 12~26KB Thecompleteinsurancesnapshotmust not be in thecontext of alargemodel.
"""
from typing import Any, Dict, List, Optional

import httpx
from langchain_core.tools import tool

from common import (INSURANCE_APP_TIMEOUT, INSURANCE_APP_WARRANTY_DETAIL_PATH,
                    INSURANCE_APP_WARRANTY_LIST_PATH, INSURANCE_QUERY_LIMIT)
from config import config_manager, logger
from core.upstream import insurance_app_rest_url



INSURANCE_TOOL_DESCRIPTION = (
    "Check thelist ofpolicies (alsoknownascontracts) that thecurrentloginusersthemselves have in thesystem."
    "When theusersays「Myinsurancepolicy.」「Whatkind ofinsurance did I get?」「Whatinsurance have Ibeenbuyinglately?」「Check mypolicy.」"
    "「Insurancenumber xxx Whats thestatus?」「Whendoes myinsurance comedue,howlong do I have topay? Howlong?」."
    "Allparameters can beomitted theuser willonly say「Check mypolicy.」Unsoldarguments,defaultreturn to therecentlyinsured 3 Chang."
    "Theusergives thepolicynumber (alsoknownascontractnumber,contractnumber, aseries ofnumbers) warranty_no; "
    "Itspassed when theusergives thepaymentordernumber. order_no.Dontmake yourpolicy."
    "If theuser islookingat thecompletefile of asinglecontract (fullcontributionperiod,graceperiod,period ofreinstatement,deadline forwaitingperiod,etc.)), "
    "Change contract_query Moreappropriate."
    "LimitationOnly theinsurancepolicy of theuseras theinsuredperson can befound andonly theobligation isincluded/To beeffective/Thegovernmenthasbeenworking on theissue of thesafety of thepeople."
    "Theinsurancepolicies that haveexpired, havebeenwithdrawn and havebeenrejected are not in thefinalstages of theoutcome."
)

CONTRACT_TOOL_DESCRIPTION = (
    "(c) Tosearch thefullfile ofaninsurancecontractaccording to thecontractnumber."
    "When theusergives thecontractnumber (alsoknownas thepolicynumber,contractnumber, aseries ofnumbers) andrequests「Check thiscontract.」「Check thiscontractnumber."
    "Correspondingcontractcontent」「What is thiscontract toprotect,howmanytimes, when it is to bepaid, andhowlong is thegraceperiod?」."
    "and insurance_query Division oflabourinsurance_query Cha.「Whatkind ofinsurance do I have?」theoverviewlist,"
    "contract_query Cha.「Thiscontract.」Fullbreakdown (paymentplan,graceperiod)/Days of re-entry,waiting andhesitation)."
    "Parameters contract_no (b)Will betransmitted,onlyby anumberclearlygivenby theuser,withoutspeculationorcompletion"
    "Only thelatter can bepassed onby theuser, and thetool ismatchedby theinclusion."
)


_WARRANTY_STATE = {
    "0": "Obligations",
    "1": "To beeffective",
    "2": "Safeguards",
    "3": "Overduesuspension",
    "4": "Settlementterminated",
    "5": "Recoveryaborted",
    "6": "ReactivateTermination",
    "7": "Termexpires",
    "8": "Refusal ofprotection",
    "9": "Relent towithdraw.",
    "10": "- Theagreement is to bewithdrawn.",
}


_ORDER_STATE = {
    "0": "Obligations",
    "1": "Paymentsmade",
    "2": "Overdue",
    "3": "Retroactivity",
    "4": "Paymentsfailed",
    "5": "Underpayment",
}


_UNDERWRITING_STATE = {
    "0": "Sendingfailed",
    "1": "In theprocess ofsecuring thesecurity.",
    "2": "Nuclearsecurityfailure",
    "3": "Nuclearsecurity issuccessful.",
}


_APPROVE_STATE = {
    "0": "Uninsured",
    "1": "BatchSendFailed",
    "2": "In theprocess ofgranting agrant.",
    "3": "Granted.",
    "4": "Thegrant is notpassed.",
}


_PERIOD_UNIT = {"DAY": "Oh, my God.", "WEEK": "Week", "MONTH": "Month", "YEAR": "Year"}

_DURATION_UNIT = {"DAY": "Oh, my God.", "WEEK": "Week", "MONTH": "Month", "YEAR": "Year"}


_LIMIT_MAX = 5

_ORDER_SHOW_MAX = 6




def _list_url() -> str:
    path = config_manager.get(INSURANCE_APP_WARRANTY_LIST_PATH, "/mined/my-warrantys")
    return insurance_app_rest_url(path)


def _detail_url(warranty_id: str) -> str:
    path = config_manager.get(INSURANCE_APP_WARRANTY_DETAIL_PATH, "/mined/detail/{warrantyId}")
    path = path.replace("{warrantyId}", str(warranty_id))
    return insurance_app_rest_url(path)


def _default_limit() -> int:
    try:
        return int(config_manager.get(INSURANCE_QUERY_LIMIT, 3))
    except (TypeError, ValueError):
        return 3


def _post(url: str, user_token: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Harmonization POST Envelopepayload Default {} (Empty body Its going to getupstream toreporterrors.See themodulenotes.)."""
    headers = {"user-token": user_token} if user_token else {}
    timeout = float(config_manager.get(INSURANCE_APP_TIMEOUT, 10))
    resp = httpx.post(url, json={} if payload is None else payload,
                      headers=headers, timeout=timeout, trust_env=False)
    resp.raise_for_status()
    body = resp.json()
    return body if isinstance(body, dict) else {}


def query_my_warranties(user_token: str = "") -> Dict[str, Any]:
    """Tranquility policyhub-insurance-app Mypolicyinterface.Return to theoriginalresponse. (code / msg / data)."""
    return _post(_list_url(), user_token)


def query_warranty_detail(warranty_id: str, user_token: str = "") -> Dict[str, Any]:
    """Tranquility policyhub-insurance-app Contractdetailsinterface (pathparameter isprimarykey) id).

    Measured and `POST /insure/warranty/{id}` Return tofullconsistency (42 Fields) /mined/detail
    Because itbelongs to..."Mine."Thefield, thesameidentitycheck, ismorecloselyaligned with the node.
    """
    return _post(_detail_url(warranty_id), user_token)




def _norm(value: Any) -> str:
    """Numberone Go tospaces and hyphens, anduse aseparatorwhilecompatible with theuserpasting."""
    return str(value or "").strip().replace(" ", "").replace("-", "")


def _date(value: Any) -> str:
    """2026-09-03 17:24:59 → 2026-09-03 (Justby theday,avoid toolongtext)."""
    text = str(value or "")
    return text[:10] if len(text) >= 10 else text


def _money(value: Any) -> str:
    """BigDecimal Sequenceinto 100.0 Thiskind offloat, takeoff themeaninglesstail. 0 (100.0 → 100, 0.12 Reservations)."""
    if value is None or value == "":
        return ""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{num:g}"


def _mask_id(value: Any) -> str:
    """I.D. SensitizationBeforeretaining 6 Back 4, Middlecode (nocompleteIDallowed in thecontext of themodel))."""
    text = _norm(value)
    if len(text) <= 10:
        return text
    return f"{text[:6]}{'*' * (len(text) - 10)}{text[-4:]}"


def _match(item: Dict[str, Any], warranty_no: Optional[str],
           order_no: Optional[str]) -> bool:
    """Bypolicynumber / Orderfilter (comprisingmatching,supportingusers toreportonly thelatter)."""
    if warranty_no:
        key = _norm(warranty_no)
        if not key or key not in _norm(item.get("warrantyNo")):
            return False
    if order_no:
        key = _norm(order_no)
        if not key:
            return False
        numbers = [_norm(o.get("orderNo")) for o in (item.get("warrantyOrderVOList") or [])]
        if not any(key in n for n in numbers if n):
            return False
    return True


def _latest_order(item: Dict[str, Any]) -> str:
    """Taking themostrecentunpaidorder (thelastpayment isgiven)"What time do you want topay?/Howmuch?"."""
    orders = [o for o in (item.get("warrantyOrderVOList") or []) if o.get("orderNo")]
    if not orders:
        return ""
    orders.sort(key=lambda o: (o.get("currentPeriod") or 0))
    unpaid = [o for o in orders if str(o.get("orderState")) != "1"]
    picked = unpaid[0] if unpaid else orders[-1]
    state = _ORDER_STATE.get(str(picked.get("orderState")), picked.get("orderState"))
    period = picked.get("currentPeriod")
    period_text = f"Imsorry. {period} Period" if period else ""
    return f"{period_text}Orders {picked.get('orderNo')} ({state})"


def _money_line(item: Dict[str, Any]) -> str:
    """Description ofpremiumsperinstalment + Totalpremium."""
    premium = _money(item.get("premium"))
    premiums = _money(item.get("premiums"))
    money = []
    if premium:
        money.append(f"Premiumspermonth {premium} Dollar")
    if premiums and premiums != premium:
        money.append(f"Totalpremium {premiums} Dollar")
    return ", ".join(money)


def _period_line(item: Dict[str, Any]) -> str:
    """Period ofsponsorship + (c)Progress ofcontributions.

    Paymentprogressprioritizes theorderreturnsupstream dutyPeriod Nonewpayment onpart of thepolicy.
    dutyPeriod=0 But no. 1 (as in thecase ofpayment of apurchaseorder)"Ididntpay thefirstone.", Misdirection ofusers.
    """
    start = _date(item.get("safeguardStartTime"))
    end = _date(item.get("safeguardEndTime"))
    if start and end:
        period = f"Guaranteeperiod {start} to {end}"
    elif start:
        period = f"Guaranteeperiod {start} Start (nofixedterminationdate))"
    else:
        period = ""
    periods = item.get("periods")
    duty = item.get("dutyPeriod")
    if not duty:
        duty = len([o for o in (item.get("warrantyOrderVOList") or [])
                    if str(o.get("orderState")) == "1"])
    pay = f"Paid {duty or 0}/{periods} Period" if periods else ""
    return "; ".join(x for x in [period, pay] if x)


def _grace_line(item: Dict[str, Any]) -> str:
    """graceperiod / Recoveryperiod / Deadline forwaitingperiod / Thehesitationperiod isover."""
    marks = []
    grace = item.get("grace")
    grace_unit = _DURATION_UNIT.get(str(item.get("graceUnit") or "").upper(), "")
    if grace not in (None, ""):
        marks.append(f"graceperiod {grace} {grace_unit}".strip())
    revival = item.get("revival")
    revival_unit = _DURATION_UNIT.get(str(item.get("revivalUnit") or "").upper(), "")
    if revival not in (None, ""):
        marks.append(f"Recoveryperiod {revival} {revival_unit}".strip())
    wait = _date(item.get("waitTime"))
    if wait:
        marks.append(f"Waitingperiod to {wait}")
    hesitation = _date(item.get("hesitationTime"))
    if hesitation:
        marks.append(f"Im just gonnahangaround. {hesitation}")
    return "; ".join(marks)


def _brief(index: int, item: Dict[str, Any]) -> List[str]:
    """Singlepolicy. → Tightmultilinedescription (neverinclude) insuranceJson)."""
    name = item.get("insuranceName") or "Unknownproduct"
    warranty_no = item.get("warrantyNo") or "-"
    state = _WARRANTY_STATE.get(str(item.get("warrantyState")), item.get("warrantyState") or "-")
    lines = [f"{index}. {name}｜Contractnumber {warranty_no}｜{state}"]

    applicant = item.get("applicantName") or ""
    head = "; ".join(x for x in [f"Insuredperson {applicant}" if applicant else "",
                                _money_line(item)] if x)
    if head:
        lines.append(f"   {head}")

    period = _period_line(item)
    if period:
        lines.append(f"   {period}")

    grace = _grace_line(item)
    if grace:
        lines.append(f"   {grace}")

    order = _latest_order(item)
    if order:
        lines.append(f"   Latestissue{order}")
    return lines


def to_readable(items: List[Dict[str, Any]], limit: int,
                warranty_no: Optional[str], order_no: Optional[str]) -> str:
    """List ofpolicies → Tighttext forlargemodels (includinguseconstraints,protectionagainstinsurancepolicy))."""
    if not items:
        cond = []
        if warranty_no:
            cond.append(f"Contractnumber「{warranty_no}」")
        if order_no:
            cond.append(f"Ordernumber「{order_no}」")
        if cond:
            return (f"Notfound{', '.join(cond)}Correspondingpolicies."
                    "PossiblecauseWrongnumberpolicyexpired/Refunded./Denial ofcoverage (thesystem canonlytrackobligations,"
                    "If you have asecuritypolicy inforce, you will need tocheck thenumber of theinsurancepolicy."
                    "Orlead it to it.「Mine.-Myinsurancepolicy.」View, do notcreatepolicyinformation.")
        return ("Novalidpolicy (systemonly forobligations,pendingvalidity,insurancepolicy in thesecurity)under thecurrentaccountnumber)."
                "Pleaseinform theuser that thepolicy is notavailable and that nopolicynumber,productnameorsecuritycontent iscreated.")

    shown = items[:limit]
    lines = [f"- We got it. {len(items)} Zhangpolicy, thefollowing is{'Mostrecently ' if not (warranty_no or order_no) else ''}"
             f"{len(shown)} Chang"]
    for i, item in enumerate(shown, start=1):
        lines.extend(_brief(i, item))
    lines.append("(a) Theabove is thetruepolicydata of thesystem, and theanswers canonly bebased on theabove-mentionedfields,withoutprejudging theamount of theguarantee,liabilityorsettlement"
                 "Specificterms andsettlements aregovernedby thepolicycontract and theinsurancecompany  sresponse.")
    return "\n".join(lines)


def to_contract_readable(item: Dict[str, Any]) -> str:
    """Singlecontracts → Fullfiletext (paymentplan,instalment) + Criticalperiod, noword. insuranceJson / FullID.)."""
    name = item.get("insuranceName") or "Unknownproduct"
    company = item.get("companyName") or ""
    warranty_no = item.get("warrantyNo") or "-"
    state = _WARRANTY_STATE.get(str(item.get("warrantyState")), item.get("warrantyState") or "-")
    underwriting = _UNDERWRITING_STATE.get(str(item.get("underwritingState")),
                                           item.get("underwritingState") or "-")
    approve = _APPROVE_STATE.get(str(item.get("approveState")), item.get("approveState") or "-")

    lines = [f"[Contractfiles]{name}" + (f" (Insurers {company})" if company else "")]
    lines.append(f"Contractnumber{warranty_no}")
    lines.append(f"Contractstatus{state}｜Nuclearsecuritystatus{underwriting}｜Status of thegrant{approve}")

    applicant = item.get("applicantName") or ""
    identity = _mask_id(item.get("applicantIdentityCard"))
    if applicant or identity:
        who = ", ".join(x for x in [applicant, f"Documents {identity}" if identity else ""] if x)
        lines.append(f"Insuredperson{who}")

    period = _period_line(item)
    if period:
        lines.append(period)

    money = _money_line(item)
    if money:
        periods = item.get("periods")
        unit = _PERIOD_UNIT.get(str(item.get("periodicUnit") or "").upper(), "")
        extra = f"Total {periods} Period" + (f" (Press{unit}Pay)" if unit else "") if periods else ""
        lines.append("; ".join(x for x in [money, extra] if x))

    grace = _grace_line(item)
    if grace:
        lines.append(grace)

    orders = [o for o in (item.get("warrantyOrderVOList") or []) if o.get("orderNo")]
    orders.sort(key=lambda o: (o.get("currentPeriod") or 0))
    if orders:
        lines.append(f"Paymentscheme (total) {len(orders)} Period): ")
        for o in orders[:_ORDER_SHOW_MAX]:
            state_text = _ORDER_STATE.get(str(o.get("orderState")), o.get("orderState") or "-")
            parts = [f"Imsorry. {o.get('currentPeriod')} Period", f"Orders {o.get('orderNo')}", state_text]
            amount = _money(o.get("premium"))
            if amount:
                parts.append(f"{amount} Dollar")
            schedule = _date(o.get("scheduleTime"))
            if schedule:
                parts.append(f"Payable {schedule}")
            paid = _date(o.get("actualTime"))
            if paid:
                parts.append(f"Paymentsmade {paid}")
            lines.append("  " + "｜".join(parts))
        if len(orders) > _ORDER_SHOW_MAX:
            lines.append(f"  ...Other {len(orders) - _ORDER_SHOW_MAX} Periodomitted")
    else:
        lines.append("Paymentplan notyetdue/Record oforderspaid")

    lines.append("Theabove is thetruecontractdata for thesystem, and theanswers canonly bebased on theabove-mentionedfields theterms of thecontract,liability andcompensationconclusions"
                 "Thepolicycontractitself and theinsurancecompanysresponse aresubject to nopresumption.")
    return "\n".join(lines)


def _error_text(body: Dict[str, Any], action: str) -> str:
    """Upstreambusinesscode → Ahumanvoice for themodel. (22003 / 53002 We have tomake adistinction. Dont get itwrong."Noinsurancepolicy.")."""
    code = body.get("code")
    msg = body.get("msg") or ""
    logger.warning(f"[Insurancetool] {action}Interfacereturnsanomaly code={code} msg={msg}")
    if str(code) == "22003":
        return "Theloginstatus isinvalid andcannot besearched.Pleaseindicate that theuser will re-enter thelogin andthenaskagain."

    if str(code) == "53002":
        return (f"{action}FailedLoginidentityfailedoraccountnumberhas notbeenbound toclientinformation."
                "Pleaseindicate that theuser re-entry isdoneif thecheck-in isstill notdone, it isrecommended tocontact themanualpassengerservice tocheck theaccountinformation.")
    return (f"{action}Failed (microcode) {code}{(': ' + msg) if msg else ''})."
            "Pleaseinform theuser that it is notavailable for the timebeing andtryagainlater and do notcreatedocumentinformation.")




def build_insurance_query_tool(user_token: str = ""):
    """
    Construct apolicyquerytool tobind thecurrentloginuser (listview)).

    user_token Captured inclosedpackages (models areinvisible,non-molecular), andproducts/Nuclearsecuritytools areconsistent.
    """

    @tool(description=INSURANCE_TOOL_DESCRIPTION)
    def insurance_query(warranty_no: Optional[str] = None,
                        order_no: Optional[str] = None,
                        limit: Optional[int] = None) -> str:
        """Querys thelist ofinsurancepolicies of thecurrentloginuser."""
        if not user_token:
            logger.warning("[Insurancetool] Missing user-token, Rejectquery")
            return ("Thepolicycannot besearchedbecause nologinidentity iscurrentlyavailable.Pleaseinform theuser that you need tolog inbefore you cansearch yourpolicy.")

        try:
            expect = int(limit) if limit is not None else _default_limit()
        except (TypeError, ValueError):
            expect = _default_limit()
        expect = max(1, min(expect, _LIMIT_MAX))

        logger.info(f"[Insurancetool] Queryinsurancepolicy warranty_no={warranty_no} order_no={order_no} limit={expect}")
        try:
            body = query_my_warranties(user_token)
        except Exception as e:
            logger.error(f"[Insurancetool] Thepolicyqueryservicefailed to call{e}")
            return ("Thepolicyqueryservice is notavailable andinformation on thepolicy is notavailable for the timebeing."
                    "Pleaseadvise theuser totryagainlater and notcreate apolicynumberorsecuritycontent.")

        if body.get("code") != 200:
            return _error_text(body, "Queryinsurancepolicy")

        data = body.get("data")
        if not data:
            logger.info("[Insurancetool] Interfacereturns thelist ofairpolicy")
            return to_readable([], expect, warranty_no, order_no)

        items = [d for d in data if _match(d, warranty_no, order_no)]
        logger.info(f"[Insurancetool] Original {len(data)} Chang,hit! {len(items)} Chang!")
        return to_readable(items, expect, warranty_no, order_no)

    return insurance_query


def build_contract_query_tool(user_token: str = ""):
    """
    Designingtools forcontractidentificationbycontractnumber (documentaryperspective)).

    Twostepsfirst my-warrantys Press inList warrantyNo Position toPrimaryKey id, Andthen theotherone. detail/{id} Takefullfile.
    Why not justdial thenumbering fordetails thedetailsinterfaceonlyaccepts themainkey id, Noreference tonumberedqueries.
    """

    @tool(description=CONTRACT_TOOL_DESCRIPTION)
    def contract_query(contract_no: str) -> str:
        """Thecontractfile iscompleteaccording to thecontractnumber."""
        key = _norm(contract_no)
        if not key:
            return "Nocontractnumber wasprovided.Pleaseask theuser toprovide thecontractnumber (insurancepolicynumber) and do notguess thenumber."
        if not user_token:
            logger.warning("[Contracttools] Missing user-token, Rejectquery")
            return ("Thecontractcannot besearchedbecause nologinidentity iscurrentlyavailable.")

        logger.info(f"[Contracttools] Searchbycontractnumber contract_no={contract_no}")
        try:
            body = query_my_warranties(user_token)
        except Exception as e:
            logger.error(f"[Contracttools] Thepolicylistservicefailed to call{e}")
            return ("Thecontractsearchservice was notavailable andcontractinformation was notavailable for the timebeing."
                    "Pleaseadvise theuser to re-tryat alaterstage and not tofabricate thecontractcontents.")

        if body.get("code") != 200:
            return _error_text(body, "Query ofcontracts")

        items = body.get("data") or []
        matched = [d for d in items if _match(d, contract_no, None)]
        if not matched:
            total = len(items)
            return (f"Nocontractnumberidentified「{contract_no}」Correspondingcontracts."
                    f"Currentaccount {total} Avalidpolicy./Contract,which did notinclude thatnumber."
                    "Possiblecausemisnumberedcontractexpired/Refunded./Denial ofcoverage (thesystem canonlytrackobligations,"
                    "If you are notable tofind out,check thenumber."
                    "Orlead to「Mine.-Myinsurancepolicy.」Look, dontmake upcontractinformation.")


        picked = matched[0]
        warranty_id = picked.get("id")
        if not warranty_id:
            logger.warning(f"[Contracttools] Missingprimarykey forhitrecord id, OtherOrganiser{picked.get('warrantyNo')}")
            return to_contract_readable(picked)

        try:
            detail_body = query_warranty_detail(str(warranty_id), user_token)
        except Exception as e:
            logger.error(f"[Contracttools] Contractdetailsservice callfailed{e}")

            return to_contract_readable(picked) + "\n (Thecontractdetailsinterface istemporarilyunavailable,above are thefields in thepolicylist)"

        if detail_body.get("code") != 200:
            logger.warning(f"[Contracttools] Detailsinterfaceanomaly code={detail_body.get('code')}, DowngradedListData")
            return to_contract_readable(picked) + "\n (Thecontractdetailsinterface istemporarilyunavailable,above are thefields in thepolicylist)"

        data = detail_body.get("data")
        if not isinstance(data, dict):
            return to_contract_readable(picked)

        logger.info(f"[Contracttools] Hitcontract {data.get('warrantyNo')} (PrimaryKey {warranty_id})")
        note = ""
        if len(matched) > 1:
            note = (f"\n (Numbering「{contract_no}」Hit. {len(matched)} Zhangscontract. This is thelatestone."
                    f" {data.get('warrantyNo')}; Ifotherpleaseprovidefullnumber)")
        return to_contract_readable(data) + note

    return contract_query


class InsuranceToolProvider:
    """
    Insurancepolicy/Thesource ofcontractualinstruments isabstractcurrentlyonlylocallyachieved (REST); 
    Iflater MCP ormixedsources, withonlynewcategories ofrealization, thehierarchy isstilldependent on get_tools().
    """

    def get_tools(self) -> List[Any]:
        raise NotImplementedError


class LocalInsuranceToolProvider(InsuranceToolProvider):
    """Locallyachievedhttpx Straight policyhub-insurance-app Myinsurancepolicy./Contractdetails REST (Passedthrough thegateway)."""

    def __init__(self, user_token: str = ""):
        self.user_token = user_token or ""

    def get_tools(self) -> List[Any]:
        return [build_insurance_query_tool(self.user_token),
                build_contract_query_tool(self.user_token)]


def get_insurance_tools(user_token: str = "") -> List[Any]:
    """List oftools forsearching for nodes of thepolicy (eachrequest to beconstructed, with thecurrentloginuser))."""
    return LocalInsuranceToolProvider(user_token).get_tools()
