## Code to generate After/Before years-based tasksets
import re
import json
import random
from pathlib import Path
from rdflib import Graph, RDF, URIRef, Literal
import argparse

def generate_equals_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' have identical start and end years as '{c}'? Answer True or False."
    elif dice == 2:
        return f"Are the starting and ending years of '{a}' and '{c}' the same? Answer True or False."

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
        return f"Does '{a}' have the same starting year as '{c}' but finish later? Answer True or False."
    elif dice == 2:
        return f"Did '{a}' initiate in the same year as '{c}' yet end later? Answer True or False."

def generate_starts_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' have the same starting year as '{c}' but finish earlier? Answer True or False."
    elif dice == 2:
        return f"Did '{a}' initiate in the same year as '{c}' yet end sooner? Answer True or False."

def generate_finishedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' initiate before the start of '{c}' and finish in the same calendar year? Answer True or False."
    elif dice == 2:
        return f"Is '{a}' starting earlier than '{c}' and concluding within the same year? Answer True or False."

def generate_finishes_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Does '{a}' initiate after the start of '{c}' and finish in the same calendar year? Answer True or False."
    elif dice == 2:
        return f"Is '{a}' starting later than '{c}' and concluding within the same year? Answer True or False."

def generate_meets_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is the end of '{a}' coinciding with the start of '{c}' in the same year? Answer True or False."
    elif dice == 2:
        return f"Does the end of '{a}' align with the beginning of '{c}' within the same year? Answer True or False."

def generate_metby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is the start of '{a}' coinciding with the end of '{c}' in the same year? Answer True or False."
    elif dice == 2:
        return f"Does the beginning of '{a}' align with the end of '{c}' within the same year? Answer True or False."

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

def create_after(g):
    ca = after_query_randompair(g)
    a = ca[1]
    c = ca[0]
    b_candidates = []
    x = random.randint(1,32)

    # x=1 for After(B,A) ^ After(C,B) -> After(C,A)
    if x == 1:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=2 for After(B,A) ^ After(B,C) -> After(C,A)
    elif x == 2:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies After(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=3 for After(A,B) ^ After(C,B) -> After(C,A)
    elif x == 3:
        #Gets all B that satisfies After(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=4 for After(B,A) ^ During(B,C) -> After(C,A)
    elif x == 4:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies During(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue   
                
    # x=5 for After(B,A) ^ During(C,B) -> After(C,A)
    elif x == 5:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue  
                
    # x=6 for After(B,A) ^ Equals(B,C) -> After(C,A)
    elif x == 6:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue   
                
    # x=7 for After(B,A) ^ Finishes(C,B) -> After(C,A)
    elif x == 7:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue  
                
    # x=8 for After(B,A) ^ Finishes(B,C) -> After(C,A)
    elif x == 8:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue   
                
    # x=9 for After(B,A) ^ Meets(B,C) -> After(C,A)
    elif x == 9:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue  
                
    # x=10 for After(B,A) ^ Meets(C,B) -> After(C,A)
    elif x == 10:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=11 for After(B,A) ^ Overlaps(B,C) -> After(C,A)
    elif x == 11:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=12 for After(B,A) ^ Overlaps(C,B) -> After(C,A)
    elif x == 12:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=13 for After(B,A) ^ Starts(B,C) -> After(C,A)
    elif x == 13:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Starts(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=14 for After(B,A) ^ Starts(C,B) -> After(C,A)
    elif x == 14:
        #Gets all B that satisfy After(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=15 for During(A,B) ^ After(C,B) -> After(C,A)
    elif x == 15:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=16 for During(B,A) ^ After(C,B) -> After(C,A)
    elif x == 16:
        #Gets all B that satisfy During(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=17 for During(A,B) ^ During(C,B) -> After(C,A)
    elif x == 17:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=18 for During(A,B) ^ Finishes(C,B) -> After(C,A)
    elif x == 18:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue  
                
    # x=19 for During(A,B) ^ Meets(B,C) -> After(C,A)
    elif x == 19:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue   
                
    # x=20 for During(A,B) ^ Overlaps(B,C) -> After(C,A)
    elif x == 20:
        #Gets all B that satisfies During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 

    # x=21 for Equals(A,B) ^ After(C,B) -> After(C,A)
    elif x == 21:
        #Gets all B that satisfies Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=22 for Finishes(A,B) ^ After(C,B) -> After(C,A)
    elif x == 22:
        #Gets all B that satisfies Finishes(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=23 for Finishes(B,A) ^ After(C,B) -> After(C,A)
    elif x == 23:
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=24 for Meets(A,B) ^ After(C,B) -> After(C,A)
    elif x == 24:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=25 for Meets(B,A) ^ After(C,B) -> After(C,A)
    elif x == 25:
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=26 for Meets(A,B) ^ Overlaps(B,C) -> After(C,A)
    elif x == 26:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=27 for Meets(A,B) ^ During(C,B) -> After(C,A)
    elif x == 27:
        #Gets all B that satisfies Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=28 for Overlaps(A,B) ^ After(C,B) -> After(C,A)
    elif x == 28:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=29 for Overlaps(A,B) ^ Meets(B,C) -> After(C,A)
    elif x == 29:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 
                
    # x=30 for Overlaps(A,B) ^ During(C,B) -> After(C,A)
    elif x == 30:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue
                
    # x=31 for Overlaps(A,B) ^ Finishes(C,B) -> After(C,A)
    elif x == 31:
        #Gets all B that satisfies Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 

    # x=32 for Overlaps(B,A) ^ After(C,B) -> After(C,A)
    elif x == 32:
        #Gets all B that satisfies Overlaps(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates)
        #Check any B satisfies After(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalAfter'), URIRef(f'{i}'))) in g:
                b = i
                return (a, b, c)
            else:
                continue 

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

def format_context(a:tuple, b:tuple, c:tuple):
    d = random.randint(1,6)
    # 1=original ordering (a->b->c)
    if d == 1:
        context = f"The event '{a[0]}' occurred between year {a[1]} and year {a[2]}. The event '{b[0]}' occurred between year {b[1]} and year {b[2]}. The event '{c[0]}' occurred between year {c[1]} and year {c[2]}."
    elif d == 2:
        context = f"The event '{a[0]}' occurred between year {a[1]} and year {a[2]}. The event '{c[0]}' occurred between year {c[1]} and year {c[2]}. The event '{b[0]}' occurred between year {b[1]} and year {b[2]}."
    elif d == 3:
        context = f"The event '{b[0]}' occurred between year {b[1]} and year {b[2]}. The event '{a[0]}' occurred between year {a[1]} and year {a[2]}. The event '{c[0]}' occurred between year {c[1]} and year {c[2]}."
    elif d == 4:
        context = f"The event '{b[0]}' occurred between year {b[1]} and year {b[2]}. The event '{c[0]}' occurred between year {c[1]} and year {c[2]}. The event '{a[0]}' occurred between year {a[1]} and year {a[2]}."
    elif d == 5:
        context = f"The event '{c[0]}' occurred between year {c[1]} and year {c[2]}. The event '{a[0]}' occurred between year {a[1]} and year {a[2]}. The event '{b[0]}' occurred between year {b[1]} and year {b[2]}."
    elif d == 6:
        context = f"The event '{c[0]}' occurred between year {c[1]} and year {c[2]}. The event '{b[0]}' occurred between year {b[1]} and year {b[2]}. The event '{a[0]}' occurred between year {a[1]} and year {a[2]}."
    return context

def create_after_prompt(sample:str, kind:str, g, event_names):
    triple = create_after(g)
    if triple == None:
        return
    if kind == "standard":
        #create tuples holding a, b, c names and years in str form
        a = (convert_rdf_to_nl(triple[0], event_names), year_as_str(get_beginning(triple[0], g)), year_as_str(get_end(triple[0], g)))
        if a[0] == "None":
            return
        b = (convert_rdf_to_nl(triple[1], event_names), year_as_str(get_beginning(triple[1], g)), year_as_str(get_end(triple[1], g)))
        if b[0] == "None":
            return
        c = (convert_rdf_to_nl(triple[2], event_names), year_as_str(get_beginning(triple[2], g)), year_as_str(get_end(triple[2], g)))
        if c[0] == "None":
            return
    elif kind == "anon":
        a = ("A", year_as_str(get_beginning(triple[0], g)), year_as_str(get_end(triple[0], g)))
        b = ("B", year_as_str(get_beginning(triple[1], g)), year_as_str(get_end(triple[1], g)))
        c = ("C", year_as_str(get_beginning(triple[2], g)), year_as_str(get_end(triple[2], g)))
        
    #check for event identity
    if (a[0] == b[0] or a[0] == c[0] or b[0] == c[0]):
        return
    else:
        context = format_context(a, b, c)
        if sample == "pos":
            task = generate_after_prompt(c[0], a[0])
        elif sample == "neg":
            d12 = random.randint(0,12)
            fs = [generate_meets_prompt(c[0], a[0]), generate_after_prompt(a[0],c[0]), generate_before_prompt(c[0],a[0]), generate_contains_prompt(a[0],c[0]), generate_during_prompt(c[0],a[0]), generate_equals_prompt(a[0],c[0]), generate_finishedby_prompt(a[0],c[0]), generate_finishes_prompt(c[0],a[0]), generate_metby_prompt(a[0],c[0]), generate_overlappedby_prompt(a[0],c[0]), generate_overlaps_prompt(c[0],a[0]), generate_startedby_prompt(a[0],c[0]), generate_starts_prompt(c[0],a[0])]
            task = fs[d12]
        prompt = context + " " + task
        return prompt

def create_before_prompt(sample:str, kind:str, g, event_names):
    triple = create_after(g)
    if triple == None:
        return
    if kind == "standard":
        a = (convert_rdf_to_nl(triple[0], event_names), year_as_str(get_beginning(triple[0], g)), year_as_str(get_end(triple[0], g)))
        if a[0] == "None":
            return
        b = (convert_rdf_to_nl(triple[1], event_names), year_as_str(get_beginning(triple[1], g)), year_as_str(get_end(triple[1], g)))
        if b[0] == "None":
            return
        c = (convert_rdf_to_nl(triple[2], event_names), year_as_str(get_beginning(triple[2], g)), year_as_str(get_end(triple[2], g)))
        if c[0] == "None":
            return
    elif kind == "anon":
        a = ("A", year_as_str(get_beginning(triple[0], g)), year_as_str(get_end(triple[0], g)))
        b = ("B", year_as_str(get_beginning(triple[1], g)), year_as_str(get_end(triple[1], g)))
        c = ("C", year_as_str(get_beginning(triple[2], g)), year_as_str(get_end(triple[2], g)))
        
    #check for event identity
    if (a[0] == b[0] or a[0] == c[0] or b[0] == c[0]):
        return
    else:
        context = format_context(a, b, c)
        if sample == "pos":
            task = generate_before_prompt(a[0], c[0])
        elif sample == "neg":
            d12 = random.randint(0,12)
            fs = [generate_meets_prompt(c[0], a[0]), generate_after_prompt(a[0],c[0]), generate_before_prompt(c[0],a[0]), generate_contains_prompt(a[0],c[0]), generate_during_prompt(c[0],a[0]), generate_equals_prompt(a[0],c[0]), generate_finishedby_prompt(a[0],c[0]), generate_finishes_prompt(c[0],a[0]), generate_metby_prompt(a[0],c[0]), generate_overlappedby_prompt(a[0],c[0]), generate_overlaps_prompt(c[0],a[0]), generate_startedby_prompt(a[0],c[0]), generate_starts_prompt(c[0],a[0])]
            task = fs[d12]
        prompt = context + " " + task
        return prompt

def generate_jsons(g, event_names):
    output_dir_after = Path(__file__).resolve().parent / "data" / "single" / "years" / "after"
    output_dir_before = Path(__file__).resolve().parent / "data" / "single" / "years" / "before"


    after_standard = { "name": "years-after-standard-task",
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
        prompt = create_after_prompt("pos", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            after_standard["examples"].append(sample)

    while len(after_standard["examples"])<501:
        prompt = create_after_prompt("neg", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            after_standard["examples"].append(sample)

    after_standard["examples"].pop(0)
    random.shuffle(after_standard["examples"])

    file_path = output_dir_after / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(after_standard, f, indent=4, ensure_ascii=False)
    

    after_abstract = { "name": "years-after-abstract-test",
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
        prompt = create_after_prompt("pos", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            after_abstract["examples"].append(sample)

    while len(after_abstract["examples"])<501:
        prompt = create_after_prompt("neg", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            after_abstract["examples"].append(sample)

    after_abstract["examples"].pop(0)
    random.shuffle(after_abstract["examples"])

    file_path = output_dir_after / "abstract_task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(after_abstract, f, indent=4, ensure_ascii=False)

    before_standard = { "name": "years-before-standard-test",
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
        prompt = create_before_prompt("pos", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            before_standard["examples"].append(sample)

    while len(before_standard["examples"])<501:
        prompt = create_before_prompt("neg", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 0, "False": 1}}
            before_standard["examples"].append(sample)

    before_standard["examples"].pop(0)
    random.shuffle(before_standard["examples"])

    file_path = output_dir_before / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(before_standard, f, indent=4, ensure_ascii=False)

    before_abstract = { "name": "years-before-abstract-test",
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

    while len(before_abstract["examples"])<250:
        prompt = create_before_prompt("pos", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"True": 1, "False": 0}}
            before_abstract["examples"].append(sample)

    while len(before_abstract["examples"])<501:
        prompt = create_before_prompt("neg", "anon", g, event_names)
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

