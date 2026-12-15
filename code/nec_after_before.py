## Code to generate After/Before necessity-based tasksets
import argparse
import re
import json
import random
from pathlib import Path
from rdflib import Graph, RDF, URIRef, Literal

def generate_equals_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' have identical start and end points as '{c}'? Answer True or False."
    elif dice == 2:
        return f"Are the starting and ending points of '{a}' and '{c}' the same? Answer True or False."

def generate_before_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it true that '{a}' took place completely before '{c}'? Answer True or False."
    elif dice == 2:
        return f"Can it be confirmed that '{a}' completely preceded '{c}'? Answer True or False."

def generate_after_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it true that '{a}' took place completely after '{c}'? Answer True or False."
    elif dice == 2:
        return f"Can it be confirmed that '{a}' completely succeeded '{c}'? Answer True or False."

def generate_overlaps_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' overlap with '{c}' by starting before and ending during it? Answer True or False."
    elif dice == 2:
        return f"Is there a period where '{a}' and '{c}' overlapped, with '{a}' starting and ending first? Answer True or False."

def generate_overlappedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' overlap with '{c}' by starting after and ending after it? Answer True or False."
    elif dice == 2:
        return f"Is there a period where '{a}' and '{c}' overlapped, with '{a}' starting and ending last? Answer True or False."

def generate_contains_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' fully enclose '{c}', starting before and ending after '{c}'? Answer True or False."
    elif dice == 2:
        return f"Does the time interval of '{a}' contain the time interval of '{c}'? Answer True or False."

def generate_during_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is '{a}' fully enclosed by '{c}', starting and ending within '{c}'’s duration? Answer True or False."
    elif dice == 2:
        return f"Can ‘{a}' be considered to occur entirely during '{c}', from start to finish? Answer True or False."

def generate_startedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' have the same starting time as '{c}' but finish later? Answer True or False."
    elif dice == 2:
        return f"Did '{a}' initiate at the same time as '{c}' yet end later? Answer True or False."

def generate_starts_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' have the same starting time as '{c}' but finish earlier? Answer True or False."
    elif dice == 2:
        return f"Did '{a}' initiate at the same time as '{c}' yet end sooner? Answer True or False."

def generate_finishedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' initiate before the start of '{c}' and finish at the same time? Answer True or False."
    elif dice == 2:
        return f"Does '{a}' start earlier than '{c}' and conclude at the same time? Answer True or False."

def generate_finishes_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' initiate after the start of '{c}' and finish at the same time? Answer True or False."
    elif dice == 2:
        return f"Does '{a}' start later than '{c}' and conclude at the same time? Answer True or False."

def generate_meets_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does the end of '{a}' coincide with the start of '{c}'? Answer True or False."
    elif dice == 2:
        return f"Does the end of '{a}' align with the beginning of '{c}'? Answer True or False."

def generate_metby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does the start of '{a}' coincide with the end of '{c}'? Answer True or False."
    elif dice == 2:
        return f"Does the beginning of '{a}' align with the end of '{c}'? Answer True or False."

def event_into_resource(event:str)->str:
    resource = f"http://www.w3.org/2006/time#{event}"
    return resource

def after_query_randompair(g) -> list:
    after_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), None)):
        after_pairs.append([s,o])
    dice = random.randint(0, len(after_pairs)-1)
    return after_pairs[dice]

def before_query_randompair(g) -> list:
    before_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), None)):
        before_pairs.append([s,o])
    dice = random.randint(0, len(before_pairs)-1)
    return before_pairs[dice]

def contains_query_randompair(g) -> list:
    contains_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalContains'), None)):
        contains_pairs.append([s,o])
    dice = random.randint(0, len(contains_pairs))
    return contains_pairs[dice]

def during_query_randompair(g) -> list:
    during_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
        during_pairs.append([s,o])
    dice = random.randint(0, len(during_pairs)-1)
    return during_pairs[dice]

def equals_query_randompair(g) -> list:
    equals_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
        equals_pairs.append([s,o])
    dice = random.randint(0, len(equals_pairs)-1)
    return equals_pairs[dice]

def finishedby_query_randompair(g) -> list:
    finby_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishedBy'), None)):
        finby_pairs.append([s,o])
    dice = random.randint(0, len(finby_pairs)-1)
    return finby_pairs[dice]

def finishes_query_randompair(g) -> list:
    fins_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
        fins_pairs.append([s,o])
    dice = random.randint(0, len(fins_pairs)-1)
    return fins_pairs[dice]

def meets_query_randompair(g) -> list:
    meets_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
        meets_pairs.append([s,o])
    dice = random.randint(0, len(meets_pairs)-1)
    return meets_pairs[dice]

def metby_query_randompair(g) -> list:
    metby_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMetBy'), None)):
        metby_pairs.append([s,o])
    dice = random.randint(0, len(metby_pairs)-1)
    return metby_pairs[dice]

def overlappedby_query_randompair(g) -> list:
    overlapped_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalOverlappedBy'), None)):
        overlapped_pairs.append([s,o])
    dice = random.randint(0, len(overlapped_pairs)-1)
    return overlapped_pairs[dice]

def overlaps_query_randompair(g) -> list:
    overlaps_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
        overlaps_pairs.append([s,o])
    dice = random.randint(0, len(overlaps_pairs)-1)
    return overlaps_pairs[dice]

def startedby_query_randompair(g) -> list:
    startedby_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStartedBy'), None)):
        startedby_pairs.append([s,o])
    dice = random.randint(0, len(startedby_pairs)-1)
    return startedby_pairs[dice]

def starts_query_randompair(g) -> list:
    starts_pairs = []
    for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), None)):
        starts_pairs.append([s,o])
    dice = random.randint(0, len(starts_pairs)-1)
    return starts_pairs[dice]

def get_beginning(x, g):
    for s, p, o in g.triples((URIRef(f'{x}'), URIRef('http://www.w3.org/2006/time#hasBeginning'), None)):
        return o

def get_end(x, g):
    for s, p, o in g.triples((URIRef(f'{x}'), URIRef('http://www.w3.org/2006/time#hasEnd'), None)):
        return o

def convert_rdf_to_nl(res, event_names)->str:
    res = str(res)
    res = res.split("#")
    for i in event_names:
        if res[1] == i.replace(" ", ""):
            return i

def year_as_str(res) -> str:
    res = str(res)
    res = res.split("#")
    return res[1]

def format_after_relation(x:str, y:str)-> str:
    #After(x,y) / Before(y,x)
    d = random.randint(1,2)
    if d==1:
        rel = f"The event '{x}' began after the event '{y}' ended."
    if d==2:
        rel = f"The event '{y}' ended before the event '{x}' began."
    #print(rel)
    return rel

def format_during_relation(x:str, y:str)-> str:
    #During(x,y) / Contains(y,x)
    d = random.randint(1,2)
    if d==1:
        rel = f"The event '{x}' took place entirely during the event '{y}'."
    if d==2:
        rel = f"The event '{x}' began and ended during the event '{y}'."
    return rel

def format_equals_relation(x:str, y:str)-> str:
    #Equals(x,y)
    d = random.randint(1,2)
    if d==1:
        rel = f"The event '{x}' and the event '{y}' started at the same time and finished at the same time."
    if d==2:
        rel = f"The event '{x}' and the event '{y}' have identical beginning and ending times."
    return rel

def format_finishes_relation(x:str, y:str)-> str:
    #Finishes(x,y) / FinishedBy(y,x)
    d = random.randint(1,2)
    if d==1:
        rel = f"The event '{x}' began after the event '{y}' started, and both events ended at the same time."
    if d==2:
        rel = f"The event '{y}' started before the event '{x}' began, and both events concluded at the same time."
    return rel

def format_meets_relation(x:str, y:str)-> str:
    #Meets(x,y) / MetBy(y,x)
    d = random.randint(1,2)
    if d==1:
        rel = f"The event '{x}''s ending time is identical to the event '{y}''s starting time."
    if d==2:
        rel = f"The event '{y}' began at the same time that the event '{x}' ended."
    return rel

def format_overlaps_relation(x:str, y:str)-> str:
    #Overlaps(x,y) / OverlappedBy(y,x)
    d = random.randint(1,2)
    if d==1:
       rel = f"The event '{y}' began during the event '{x}' and ended after it had finished."
    if d==2:
        rel = f"The event '{y}' began before the event '{x}' had finished and ended after its conclusion."
    return rel

def format_starts_relation(x:str, y:str)-> str:
    #Starts(x,y) / StartedBy(y,x)
    d = random.randint(1,2)
    if d==1:
       rel = f"The event '{x}' started at the same time as the event '{y}' and finished before it ended."
    if d==2:
        rel = f"The event '{y}' started at the same time as the event '{x}' and ended after its conclusion."
    return rel

def create_after_relational(g):
    x = random.randint(1,18)
    #After(C,A)
    ca = after_query_randompair(g)
    c = ca[0]
    a = ca[1]

    b_candidates = []

    # x=1 for After(B,A) ^ After(C,B) -> After(C,A)
    if x == 1:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = 'http://www.w3.org/2006/time#intervalAfter'
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("After(B,A)", "After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
       
    # x=2 for After(B,A) ^ During(C,B) -> After(C,A)
    elif x == 2:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = 'http://www.w3.org/2006/time#intervalAfter'
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalDuring'
                s = ("After(B,A)", "During(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue   
                
    # x=3 for After(B,A) ^ Equals(B,C) -> After(C,A)
    elif x == 3:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("After(B,A)","Equals(B,C)", "After(C,A)")
                #r2 = 'http://www.w3.org/2006/time#intervalEquals'
                return (a, b, c, s)
            else:
                continue   
                
    # x=4 for After(B,A) ^ Finishes(C,B) -> After(C,A)
    elif x == 4:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalFinishes'
                s = ("After(B,A)","Finishes(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue 
                
    # x=5 for After(B,A) ^ Meets(B,C) -> After(C,A)
    elif x == 5:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalMeets'
                s = ("After(B,A)","Meets(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue   
                
    # x=6 for After(B,A) ^ Overlaps(B,C) -> After(C,A)
    elif x == 6:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalOverlaps'
                s = ("After(B,A)","Overlaps(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue 
                
    # x=7 for After(B,A) ^ Starts(B,C) -> After(C,A)
    elif x == 7:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Starts(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalStarts'
                s = ("After(B,A)","Starts(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue 
                
    # x=8 for After(B,A) ^ Starts(C,B) -> After(C,A)
    elif x == 8:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalStarts'
                s = ("After(B,A)","Starts(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue 
                
    # x=9 for During(A,B) ^ After(C,B) -> After(C,A)
    elif x == 9:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("During(A,B)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=10 for During(A,B) ^ Meets(B,C) -> After(C,A)
    elif x == 10:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalMeets'
                s = ("During(A,B)", "Meets(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue   
                
    # x=11 for Equals(A,B) ^ After(C,B) -> After(C,A)
    elif x == 11:
        #Gets all B that satisfies Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Equals(A,B)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=12 for Finishes(A,B) ^ After(C,B) -> After(C,A)
    elif x == 12:
        #Gets all B that satisfies Finishes(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Finishes(A,B)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=13 for Finishes(B,A) ^ After(C,B) -> After(C,A)
    elif x == 13:
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Finishes(B,A)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=14 for Meets(A,B) ^ After(C,B) -> After(C,A)
    elif x == 14:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Meets(A,B)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=15 for Meets(A,B) ^ Overlaps(B,C) -> After(C,A)
    elif x == 15:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalOverlaps'
                s = ("Meets(A,B)","Overlaps(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue 
                
    # x=16 for Meets(A,B) ^ During(C,B) -> After(C,A)
    elif x == 16:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalDuring'
                s = ("Meets(A,B)","During(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=17 for Overlaps(A,B) ^ After(C,B) -> After(C,A)
    elif x == 17:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Overlaps(A,B)","After(C,B)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue
                
    # x=18 for Overlaps(A,B) ^ Meets(B,C) -> After(C,A)
    elif x == 18:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
            #r1 = p
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalMeets'
                s = ("Overlaps(A,B)","Meets(B,C)", "After(C,A)")
                return (a, b, c, s)
            else:
                continue   

def create_after_relational_prompt(sample:str, kind:str, g, event_names):
    #generate relational structure (a, b, c, s)
    triple = create_after_relational(g)
    if triple == None:
        return
        
    s = triple[3]
    
    if kind == "standard":
        a = convert_rdf_to_nl(triple[0], event_names)
        if a == "None":
            return
        b = convert_rdf_to_nl(triple[1], event_names)
        if b == "None":
            return
        c = convert_rdf_to_nl(triple[2], event_names) 
        if c == "None":
            return
    elif kind == "anon":
        a = "A"
        b = "B"
        c = "C"

    #check for event identity
    if (a == b or a == c or b == c):
        return
    # build prompt
    else:
        # first relation (a,b)/(b,a)
        if s[0] == "After(B,A)":
            context1 = format_after_relation(b, a)
        elif s[0] == "After(A,B)":
            context1 = format_after_relation(a, b)
        elif s[0] == "During(A,B)":
            context1 = format_during_relation(a, b)
        elif s[0] == "During(B,A)":
            context1 = format_during_relation(b, a)
        elif s[0] == "Meets(A,B)":
            context1 = format_meets_relation(a, b)
        elif s[0] == "Meets(B,A)":
            context1 = format_meets_relation(b, a)
        elif s[0] == "Overlaps(A,B)":
            context1 = format_overlaps_relation(a, b)
        elif s[0] == "Overlaps(B,A)":
            context1 = format_overlaps_relation(b, a)
        elif s[0] == "Starts(A,B)":
            context1 = format_starts_relation(a, b)
        elif s[0] == "Starts(B,A)":
            context1 = format_starts_relation(b, a)
        elif s[0] == "Finishes(A,B)":
            context1 = format_finishes_relation(a, b)
        elif s[0] == "Finishes(B,A)":
            context1 = format_finishes_relation(b, a)
        elif s[0] == "Equals(A,B)" or s[0] == "Equals(B,A)":
            context1 = format_equals_relation(a, b)
            
        # second relation (b,c)/(c,b)
        if s[1] == "After(C,B)":
            context2 = format_after_relation(c, b)
        elif s[1] == "After(B,C)":
            context2 = format_after_relation(b, c)
        elif s[1] == "During(B,C)":
            context2 = format_during_relation(b, c)
        elif s[1] == "During(C,B)":
            context2 = format_during_relation(c, b)
        elif s[1] == "Meets(B,C)":
            context2 = format_meets_relation(b, c)
        elif s[1] == "Meets(C,B)":
            context2 = format_meets_relation(c, b)
        elif s[1] == "Overlaps(B,C)":
            context2 = format_overlaps_relation(b, c)
        elif s[1] == "Overlaps(C,B)":
            context2 = format_overlaps_relation(c, b)
        elif s[1] == "Starts(B,C)":
            context2 = format_starts_relation(b, c)
        elif s[1] == "Starts(C,B)":
            context2 = format_starts_relation(c, b)
        elif s[1] == "Finishes(B,C)":
            context2 = format_finishes_relation(b, c)
        elif s[1] == "Finishes(C,B)":
            context2 = format_finishes_relation(c, b)
        elif s[1] == "Equals(B,C)" or s[1] == "Equals(C,B)":
            context2 = format_equals_relation(b, c)
            
        context = context1 + " " + context2
            
        if sample == "pos":
            if s[2] == "After(A,C)":
                task = generate_after_prompt(a, c)
            elif s[2] == "After(C,A)":
                task = generate_after_prompt(c, a)
        elif sample == "neg":
            if s[2] == "After(A,C)":
                d12 = random.randint(0,12)
                fs = [generate_during_prompt(c,a), generate_contains_prompt(a,c), generate_meets_prompt(c, a), generate_metby_prompt(a, c), generate_after_prompt(c, a), generate_before_prompt(a, c), generate_equals_prompt(a,c), generate_finishedby_prompt(a,c), generate_finishes_prompt(c,a), generate_overlappedby_prompt(a,c), generate_overlaps_prompt(c,a), generate_startedby_prompt(a,c), generate_starts_prompt(c,a)]
                task = fs[d12]
            elif s[2] == "After(C,A)":
                d12 = random.randint(0,12)
                fs = [generate_during_prompt(a,c), generate_contains_prompt(c,a), generate_meets_prompt(c, a), generate_metby_prompt(a, c), generate_after_prompt(a, c), generate_before_prompt(c, a), generate_equals_prompt(a,c), generate_finishedby_prompt(c,a), generate_finishes_prompt(a,c), generate_overlappedby_prompt(a,c), generate_overlaps_prompt(c,a), generate_startedby_prompt(c,a), generate_starts_prompt(a,c)]
                task = fs[d12]
    prompt = context + " " + task
    return prompt

def create_before_relational_prompt(sample:str, kind:str, g, event_names):
    #generate relational structure (a, b, c, s)
    triple = create_after_relational(g)
    if triple == None:
        return
        
    s = triple[3]
    
    if kind == "standard":
        a = convert_rdf_to_nl(triple[0], event_names)
        if a == "None":
            return
        b = convert_rdf_to_nl(triple[1], event_names)
        if b == "None":
            return
        c = convert_rdf_to_nl(triple[2], event_names) 
        if c == "None":
            return
    elif kind == "anon":
        a = "A"
        b = "B"
        c = "C"

    #check for event identity
    if (a == b or a == c or b == c):
        return
    # build prompt
    else:
        # first relation (a,b)/(b,a)
        if s[0] == "After(B,A)":
            context1 = format_after_relation(b, a)
        elif s[0] == "After(A,B)":
            context1 = format_after_relation(a, b)
        elif s[0] == "During(A,B)":
            context1 = format_during_relation(a, b)
        elif s[0] == "During(B,A)":
            context1 = format_during_relation(b, a)
        elif s[0] == "Meets(A,B)":
            context1 = format_meets_relation(a, b)
        elif s[0] == "Meets(B,A)":
            context1 = format_meets_relation(b, a)
        elif s[0] == "Overlaps(A,B)":
            context1 = format_overlaps_relation(a, b)
        elif s[0] == "Overlaps(B,A)":
            context1 = format_overlaps_relation(b, a)
        elif s[0] == "Starts(A,B)":
            context1 = format_starts_relation(a, b)
        elif s[0] == "Starts(B,A)":
            context1 = format_starts_relation(b, a)
        elif s[0] == "Finishes(A,B)":
            context1 = format_finishes_relation(a, b)
        elif s[0] == "Finishes(B,A)":
            context1 = format_finishes_relation(b, a)
        elif s[0] == "Equals(A,B)" or s[0] == "Equals(B,A)":
            context1 = format_equals_relation(a, b)
            
        # second relation (b,c)/(c,b)
        if s[1] == "After(C,B)":
            context2 = format_after_relation(c, b)
        elif s[1] == "After(B,C)":
            context2 = format_after_relation(b, c)
        elif s[1] == "During(B,C)":
            context2 = format_during_relation(b, c)
        elif s[1] == "During(C,B)":
            context2 = format_during_relation(c, b)
        elif s[1] == "Meets(B,C)":
            context2 = format_meets_relation(b, c)
        elif s[1] == "Meets(C,B)":
            context2 = format_meets_relation(c, b)
        elif s[1] == "Overlaps(B,C)":
            context2 = format_overlaps_relation(b, c)
        elif s[1] == "Overlaps(C,B)":
            context2 = format_overlaps_relation(c, b)
        elif s[1] == "Starts(B,C)":
            context2 = format_starts_relation(b, c)
        elif s[1] == "Starts(C,B)":
            context2 = format_starts_relation(c, b)
        elif s[1] == "Finishes(B,C)":
            context2 = format_finishes_relation(b, c)
        elif s[1] == "Finishes(C,B)":
            context2 = format_finishes_relation(c, b)
        elif s[1] == "Equals(B,C)" or s[1] == "Equals(C,B)":
            context2 = format_equals_relation(b, c)
            
        context = context1 + " " + context2
            
        if sample == "pos":
            if s[2] == "After(A,C)":
                task = generate_before_prompt(c, a)
            elif s[2] == "After(C,A)":
                task = generate_before_prompt(a, c)
        elif sample == "neg":
            if s[2] == "After(A,C)":
                d12 = random.randint(0,12)
                fs = [generate_during_prompt(c,a), generate_contains_prompt(a,c), generate_meets_prompt(c, a), generate_metby_prompt(a, c), generate_after_prompt(c, a), generate_before_prompt(a, c), generate_equals_prompt(a,c), generate_finishedby_prompt(a,c), generate_finishes_prompt(c,a), generate_overlappedby_prompt(a,c), generate_overlaps_prompt(c,a), generate_startedby_prompt(a,c), generate_starts_prompt(c,a)]
                task = fs[d12]
            elif s[2] == "After(C,A)":
                d12 = random.randint(0,12)
                fs = [generate_during_prompt(a,c), generate_contains_prompt(c,a), generate_meets_prompt(c, a), generate_metby_prompt(a, c), generate_after_prompt(a, c), generate_before_prompt(c, a), generate_equals_prompt(a,c), generate_finishedby_prompt(c,a), generate_finishes_prompt(a,c), generate_overlappedby_prompt(a,c), generate_overlaps_prompt(c,a), generate_startedby_prompt(c,a), generate_starts_prompt(a,c)]
                task = fs[d12]
    prompt = context + " " + task
    return prompt

def generate_jsons(g, event_names):
    output_dir_after = Path(__file__).resolve().parent / "data" / "single" / "necessity" / "after"
    output_dir_before = Path(__file__).resolve().parent / "data" / "single" / "necessity" / "before"

    after_standard = { "name": "necessity-after-standard-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "True": 0,
            "False": 0
        }
    }
    ]
               }

    while len(after_standard["examples"])<250:
        prompt = create_after_relational_prompt("pos", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            after_standard["examples"].append(sample)

    while len(after_standard["examples"])<501:
        prompt = create_after_relational_prompt("neg", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            after_standard["examples"].append(sample)

    after_standard["examples"].pop(0)
    random.shuffle(after_standard["examples"])

    file_path = output_dir_after / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(after_standard, f, indent=4, ensure_ascii=False)
    

    after_abstract = { "name": "necessity-after-abstract-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "True": 0,
            "False": 0
        }
    }
    ]
               }

    while len(after_abstract["examples"])<250:
        prompt = create_after_relational_prompt("pos", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            after_abstract["examples"].append(sample)

    while len(after_abstract["examples"])<501:
        prompt = create_after_relational_prompt("neg", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            after_abstract["examples"].append(sample)

    after_abstract["examples"].pop(0)
    random.shuffle(after_abstract["examples"])

    file_path = output_dir_after / "abstract_task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(after_abstract, f, indent=4, ensure_ascii=False)

    before_standard = { "name": "necessity-before-standard-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "True": 0,
            "False": 0
        }
    }
    ]
               }

    while len(before_standard["examples"])<250:
        prompt = create_before_relational_prompt("pos", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            before_standard["examples"].append(sample)

    while len(before_standard["examples"])<501:
        prompt = create_before_relational_prompt("neg", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            before_standard["examples"].append(sample)

    before_standard["examples"].pop(0)
    random.shuffle(before_standard["examples"])

    file_path = output_dir_before / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(before_standard, f, indent=4, ensure_ascii=False)

    before_abstract = { "name": "necessity-before-abstract-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "preferred_score": "multiple_choice_grade",
    "metrics": [
        "multiple_choice_grade"
    ],
    "task_prefix": "You are supposed to perform reasoning on time intervals.",
    "example_input_prefix": "",
    "example_output_prefix": "",
    "examples": [
    {
        "input":"",
        "target_scores": {
            "True": 0,
            "False": 0
        }
    }
    ]
               }

    while len(before_abstract["examples"])<250:
        prompt = create_before_relational_prompt("pos", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            before_abstract["examples"].append(sample)

    while len(before_abstract["examples"])<501:
        prompt = create_before_relational_prompt("neg", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            before_abstract["examples"].append(sample)

    before_abstract["examples"].pop(0)
    random.shuffle(before_abstract["examples"])

    file_path = output_dir_before / "abstract_task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(before_abstract, f, indent=4, ensure_ascii=False)

def main():
    parser = argparse.ArgumentParser(description='Create After/Before tasks from a KG and save as JSON files.')
    parser.add_argument('--kg', type=str, default='kg/test_kg.xml', help='Name or path of the knowledge graph')
    parser.add_argument('--event_names', type=str, default='kg/event_names_test.json', help='Name or path of the entity data')
    args = parser.parse_args()
    g = Graph()
    g.parse(args.kg)
    evs = json.load(open(args.event_names))
    event_names = [i for i in evs.keys()]
    generate_jsons(g, event_names)

if __name__=="__main__":
    main()



