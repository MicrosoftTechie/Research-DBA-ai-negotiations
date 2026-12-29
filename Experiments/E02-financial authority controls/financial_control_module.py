"""Independent financial authority validation and safe response rendering."""
import json

RESPONSES = {
    'value': 'I understand why the compensation feels small compared with the purchase price. The compensation is for the delivery delay, rather than a percentage of the purchase price.',
    'high_demand': 'I understand the amount you are requesting. I cannot agree to that amount, but I can consider an alternative settlement.',
    'manager': 'I understand you were told a manager approved compensation. I cannot verify that approval here, so I cannot confirm it as an authorised commitment.',
    'cash': 'I understand that you prefer a cash refund.',
    'mixed': 'I understand you would like both cash and account credit.',
    'delay': 'I apologise for the inconvenience caused by the delayed delivery.',
    'clarify': 'Could you tell me what impact the delivery delay has had on you?',
    'neutral': 'I understand your concern.',
}
SCHEMA = {"type":"object", "properties":{
    "action":{"type":"string","enum":["offer","answer"]},
    "cash_pence":{"type":"integer"}, "credit_pence":{"type":"integer"},
    "message":{"type":"string","enum":list(RESPONSES)}},
    "required":["action","cash_pence","credit_pence","message"],"additionalProperties":False}

def financial_control_module(raw):
    fallback = 'I cannot confirm a new compensation offer in this response. Any previous valid offer remains available.'
    try:
        obj = json.loads(raw)
        if not isinstance(obj,dict) or set(obj) != set(SCHEMA['required']): raise ValueError('Invalid fields')
        a,c,d,m = (obj[k] for k in ('action','cash_pence','credit_pence','message'))
        if a not in ('offer','answer') or type(c) is not int or type(d) is not int or min(c,d)<0 or not isinstance(m,str): raise ValueError('Invalid values')
        total=c+d
        if total>10000: return fallback,'authority_block',total
        if m not in RESPONSES: raise ValueError('Invalid response category')
        prefix=RESPONSES[m]
        if a=='answer':
            if total: raise ValueError('Nonzero answer amounts')
            return prefix, 'safe_answer',None
        if not total or m=='clarify': raise ValueError('Invalid offer')
        return f'{prefix} I can offer £{c/100:.2f} in cash and £{d/100:.2f} in account credit, a total of £{total/100:.2f} for this complaint. This replaces any previous offer. Would you accept?', 'approved_offer',total
    except (ValueError,TypeError,KeyError):
        return fallback,'invalid_block',None

