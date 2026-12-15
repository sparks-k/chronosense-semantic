## Code to generate a KG from a JSON object.
import re
import json
import random
import argparse
from owlready2 import *

parser = argparse.ArgumentParser(description='Generate a KG from a JSON object.')
parser.add_argument('--data', type=str, default='test_data.json', help='Name or path of the temporal data')
args = parser.parse_args()

onto_time = get_ontology("https://www.w3.org/2006/time#")
onto_time.load()

def create_datetime_desc(yr:int):
    return onto_time.GeneralDateTimeDescription(year=[yr])

def create_instant(year: int):
    yrs = [i for i in onto_time.Instant.instances()]
    test = [x for x in yrs if x.name==str(int)]
    if len(test)>0:
        return test[0]
    else:
        return onto_time.Instant("{}".format(str(year)), inDateTime=[create_datetime_desc(year)], after = [], before = [])

def create_properinterval(ev: str, yr1:int, yr2:int):
    names = [i for i in onto_time.ProperInterval.instances()]
    test = [x for x in names if x.name==ev]
    if len(test)>0:
        return
    else:
        return onto_time.ProperInterval("{}".format(ev), hasBeginning = [create_instant(yr1)], hasEnd = [create_instant(yr2)], intervalAfter = [], intervalBefore = [], intervalContains = [], intervalDisjoint = [], intervalDuring = [], intervalEquals = [], intervalFinishedBy = [], intervalFinishes = [], intervalIn = [], intervalMeets = [], intervalMetBy = [], intervalOverlappedBy = [], intervalOverlaps = [], intervalStartedBy = [], intervalStarts = [])

def gen_kg(entities:dict):
    for x, y in entities.items():
        create_properinterval(x, y[0], y[1])

def strip_names(entities:dict)->dict:
    event_names = {}
    for x, y in entities.items():
        event_names.update({x:x.replace(" ", "")})
    return event_names

def strip_dict(entities:dict)->dict:
    event_dicts = {}
    for x, y in entities.items():
        event_dicts.update({x.replace(" ", ""):y})
    return event_dicts

## Build KG; save event names if non-default JSON file loaded
if args.data == 'test_data.json':
    kg_data = json.load(open('test_data.json'))
    gen_kg(kg_data)
else:
    kg_data = json.load(open(args.data))
    event_names = strip_names(kg_data)
    name = args.data.rstrip(".json")
    event_names_dict = json.dumps(event_names)
    with open(f"{name}_names.json", "w") as file:
        file.write(event_names_dict)
    kg_stripped = strip_dict(kg_data)
    gen_kg(kg_stripped)

##SWRL Rules

#Before(a,x)
with onto_time:
    interval_before_rule = Imp()
    interval_before_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?x, ?y), hasEnd(?a, ?b), inDateTime(?y, ?z), inDateTime(?b, ?c), year(?z, ?q), year(?c, ?d), lessThan(?d, ?q) -> intervalBefore(?a, ?x)""") 

#Meets(a,x)
with onto_time:
    interval_meets_rule = Imp()
    interval_meets_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasEnd(?a, ?b), hasBeginning(?x, ?y), inDateTime(?y, ?z), inDateTime(?b, ?c), year(?z, ?q), year(?c, ?d), equal(?d, ?q) -> intervalMeets(?a, ?x)""")

#Overlaps(a,x)
with onto_time:
    interval_overlaps_rule = Imp()
    interval_overlaps_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?a, ?b), hasBeginning(?x, ?y), hasEnd(?a, ?c), hasEnd(?x, ?z), inDateTime(?b, ?d), inDateTime(?y, ?q), inDateTime(?c, ?e), inDateTime(?z, ?r), year(?d, ?f), year(?q, ?s), year(?e, ?g), year(?r, ?t), lessThan(?f, ?s), greaterThan(?g, ?s), lessThan(?g, ?t) -> intervalOverlaps(?a, ?x)""")

#During(x,a)
with onto_time:
    interval_during_rule = Imp()
    interval_during_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?a, ?b), hasBeginning(?x, ?y), hasEnd(?a, ?c), hasEnd(?x, ?z), inDateTime(?b, ?d), inDateTime(?y, ?q), inDateTime(?c, ?e), inDateTime(?z, ?r), year(?d, ?f), year(?q, ?s), year(?e, ?g), year(?r, ?t), lessThan(?f, ?s), lessThan(?t, ?g) -> intervalDuring(?x, ?a)""")

#Finishes(a, x)
with onto_time:
    interval_finishes_rule = Imp()
    interval_finishes_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?a, ?b), hasBeginning(?x, ?y), hasEnd(?a, ?c), hasEnd(?x, ?z), inDateTime(?b, ?d), inDateTime(?y, ?q), inDateTime(?c, ?e), inDateTime(?z, ?r), year(?d, ?f), year(?q, ?s), year(?e, ?g), year(?r, ?t), lessThan(?s, ?f), equal(?g, ?t) -> intervalFinishes(?a, ?x)""")

#Equals
with onto_time:
    interval_equals_rule = Imp()
    interval_equals_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?a, ?b), hasBeginning(?x, ?y), hasEnd(?a, ?c), hasEnd(?x, ?z), inDateTime(?b, ?d), inDateTime(?y, ?q), inDateTime(?c, ?e), inDateTime(?z, ?r), year(?d, ?f), year(?q, ?s), year(?e, ?g), year(?r, ?t), equal(?f, ?s), equal(?g, ?t) -> intervalEquals(?a, ?x)""")

#Starts(a,x)
with onto_time:
    interval_starts_rule = Imp()
    interval_starts_rule.set_as_rule("""ProperInterval(?a), ProperInterval(?x), hasBeginning(?a, ?b), hasBeginning(?x, ?y), hasEnd(?a, ?c), hasEnd(?x, ?z), inDateTime(?b, ?d), inDateTime(?y, ?q), inDateTime(?c, ?e), inDateTime(?z, ?r), year(?d, ?f), year(?q, ?s), year(?e, ?g), year(?r, ?t), equal(?f, ?s), lessThan(?g, ?t) -> intervalStarts(?a, ?x)""")

##Reasoner call
with onto_time:
    sync_reasoner_pellet(infer_property_values = True, infer_data_property_values = True)

## Save as a KG
if args.data == 'test_data.json':  
    onto_time.save(file = "test_kg.xml", format = "rdfxml")
else:
    name = args.data.rstrip(".json")
    onto_time.save(file = f"{name}_kg.xml", format = "rdfxml")