## Code to generate Meets/MetBy possibility-based tasksets
import argparse
import re
import json
import random
from pathlib import Path
from rdflib import Graph, RDF, URIRef, Literal

def generate_equals_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Could it have been possible for '{a}' to start and end at the same time as '{c}' did? Answer Yes or No."
    elif dice == 2:
        return f"Is there any possibility that '{a}' and '{c}' have identical start and end times? Answer Yes or No."

def generate_before_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that '{a}' took place entirely before '{c}'? Answer Yes or No."
    elif dice == 2:
        return f"“Is there a possibility that '{a}' occurred entirely before '{c}' began? Answer Yes or No."

def generate_after_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is there any possibility that '{a}' occurred entirely after '{c}'? Answer Yes or No."
    elif dice == 2:
        return f"Was it possible for '{a}' to begin after '{c}' had ended? Answer Yes or No."

def generate_overlaps_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Could '{a}' have overlapped '{c}', with {a} starting and ending first? Answer Yes or No."
    elif dice == 2:
        return f"Was there any possible period where '{a}' and '{c}' could have overlapped, with '{a}' starting and ending first? Answer Yes or No."

def generate_overlappedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Was it possible for '{a}' to have been overlapped by '{c}', with '{a}' starting and ending last? Answer Yes or No."
    elif dice == 2:
        return f"Could there have been a period where '{a}' and '{c}' overlapped, with '{a}' starting and ending last? Answer Yes or No."

def generate_contains_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that '{c}'’s timespan was entirely enveloped by '{a}'’s? Answer Yes or No."
    elif dice == 2:
        return f"Could the time interval of '{a}' contain the time interval of '{c}'? Answer Yes or No."

def generate_during_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that '{a}' took place entirely during '{c}'’s timespan? Answer Yes or No."
    elif dice == 2:
        return f"Is there a possibility that '{a}' began and ended within '{c}'’s duration? Answer Yes or No."

def generate_startedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that '{a}' had the same starting time as '{c}' but finished later? Answer Yes or No."
    elif dice == 2:
        return f"Could '{a}' have begun at the same time as '{c}' and yet ended later? Answer Yes or No."

def generate_starts_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Could '{a}' have had the same starting time as '{c}', yet have finished earlier? Answer Yes or No."
    elif dice == 2:
        return f"Is there any possibility that '{a}' began at the same time as '{c}', but ended sooner? Answer Yes or No."

def generate_finishedby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that '{a}' began before the start of '{c}' and finished at the same time? Answer Yes or No."
    elif dice == 2:
        return f"Could '{a}' have started earlier than '{c}' and concluded at the same time? Answer Yes or No."

def generate_finishes_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Could '{a}' have begun after the start of '{c}' while finishing at the same time? Answer Yes or No."
    elif dice == 2:
        return f"Is there a possibility that '{a}' started later than '{c}', and concluded at the same time? Answer Yes or No."

def generate_meets_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible for the end of '{a}' to coincide with the start of '{c}'? Answer Yes or No."
    elif dice == 2:
        return f"Could the end of '{a}' have aligned with the beginning of '{c}'? Answer Yes or No."

def generate_metby_prompt(a, c)->str:
    dice = random.randint(1,2)
    if dice == 1:
        return f"Is it possible that the start of '{a}' coincided with the end of '{c}'? Answer Yes or No."
    elif dice == 2:
        return f"Would it be possible for the beginning of '{a}' to align with the end of '{c}'? Answer Yes or No."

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

def create_meets_relational(g):
    x = random.randint(1,24)
    # Necessary structures
    if 1 <= x <= 4: 
        #Meets(A,C)
        ac = meets_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif 5 <= x <= 8:
        #Meets(C,A)
        ca = meets_query_randompair(g)
        c = ca[0]
        a = ca[1]
    elif 9 <= x <= 24:
        #Meets(A,C)
        ac = meets_query_randompair(g)
        a = ac[0]
        c = ac[1]

    b_candidates = []

    # x = [1,4] -> Meets(A,C)

    # x=1 for Meets(A,B) ^ Starts(B,C) -> Meets(A,C)
    if x == 1: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(A,B)", "Starts(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=2 for Meets(A,B) ^ Starts(C,B) -> Meets(A,C)
    if x == 2: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(A,B)", "Starts(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=3 for Meets(A,B) ^ Equals(B,C) -> Meets(A,C)
    if x == 3: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(A,B)", "Equals(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=4 for Finishes(B,A) ^ Meets(B,C) -> Meets(A,C)
    if x == 4: 
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(B,A)", "Meets(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue
  

    # x = [5,24] -> Meets(C,A)

   # x=5 for Meets(B,A) ^ Finishes(B,C) -> Meets(C,A)
    if x == 5: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(B,A)","Finishes(B,C)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=6 for Meets(B,A) ^ Finishes(C,B) -> Meets(C,A)
    if x == 6: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(B,A)", "Finishes(C,B)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=7 for Meets(B,A) ^ Equals(B,C) -> Meets(C,A)
    if x == 7: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(B,A)","Equals(B,C)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=8 for Starts(B,A) ^ Meets(C,B) -> Meets(C,A)
    if x == 8:
        #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Meets(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(B,A)","Meets(C,B)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue     

    # Possible structures

    # x=9 for Before(A,B) ^ Before(C,B) ^ Meets(A,C)
    if x == 9:
        #Gets all B that satisfy Before(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Before(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Before(A,B)", "Before(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue
                
    # x=10 for Before(B,A) ^ Before(B,C) ^ Meets(A,C)
    if x == 10:
        #Gets all B that satisfy Before(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Before(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Before(B,A)", "Before(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue
    
   # x=11 for Before(A,B) ^ Meets(C,B) ^ Meets(A,C)
    if x == 11:
        #Gets all B that satisfy Before(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Before(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Before(A,B)", "Meets(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

                 
    # x=12 for Before(B,A) ^ Meets(B,C) ^ Meets(A,C)
    if x == 12:
        #Gets all B that satisfy Before(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Before(B,A)", "Meets(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

   # x=13 for Before(A,B) ^ Overlaps(C,B) ^ Meets(A,C)
    if x == 13:
        #Gets all B that satisfy Before(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Before(A,B)", "Overlaps(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=14 for Before(B,A) ^ Overlaps(B,C) ^ Meets(A,C)
    if x == 14:
        #Gets all B that satisfy Before(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Before(B,A)", "Overlaps(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=15 for Before(B,A) ^ Overlaps(C,B) ^ Meets(A,C)
    if x == 15:
        #Gets all B that satisfy Before(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Before(B,A)", "Overlaps(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=16 for Before(B,A) ^ During(B,C) ^ Meets(A,C)
    if x == 16:
        #Gets all B that satisfy Before(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies During(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Before(B,A)", "During(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=17 for Before(A,B) ^ Finishes(B,C) ^ Meets(A,C)
    if x == 17: 
        #Gets all B that satisfy Before(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
         #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Before(A,B)", "Finishes(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=18 for Meets(B,A) ^ Before(B,C) ^ Meets(A,C)
    if x == 18: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Before(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(B,A)", "Before(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=19 for During(A,B) ^ Finishes(C,B) -> Meets(A,C)
    if x == 19: 
        #Gets all B that satisfy During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("During(A,B)", "Finishes(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=20 for During(A,B) ^ During(C,B) -> Meets(A,C)
    if x == 20: 
         #Gets all B that satisfy During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                s = ("During(A,B)", "During(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=21 for During(A,B) ^ Overlaps(B,C) -> Meets(A,C)
    if x == 21: 
        #Gets all B that satisfy During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                s = ("During(A,B)", "Overlaps(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=22 for During(A,B) ^ Before(B,C) -> Meets(A,C)
    if x == 22: 
        #Gets all B that satisfy During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Before(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{c}'))) in g:
                b = i
                s = ("During(A,B)", "Before(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=23 for Starts(A,B) ^ Finishes(C,B) -> Meets(A,C)
    if x == 23: 
        #Gets all B that satisfy Starts(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates)
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(A,B)", "Finishes(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue
                
    # x=24 for Starts(B,A) ^ Before(B,C) -> Meets(A,C)
    if x == 24: 
        #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Before(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalBefore'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Starts(B,A)", "Before(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

def create_meets_modal_prompt(kind:str, g, event_names):
    #generate relational structure (a, b, c, s)
    triple = create_meets_relational(g)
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
        elif s[0] == "Before(A,B)":
            context1 = format_after_relation(b, a)
        elif s[0] == "Before(B,A)":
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
        elif s[1] == "Before(C,B)":
            context2 = format_after_relation(b, c)
        elif s[1] == "Before(B,C)":
            context2 = format_after_relation(c, b)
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
            
        if s[2] == "Meets(A,C)":
            task = generate_meets_prompt(a, c)
        elif s[2] == "Meets(C,A)":
            task = generate_meets_prompt(c, a)

    prompt = context + " " + task
    return prompt

def create_metby_modal_prompt(kind:str, g, event_names):
    #generate relational structure (a, b, c, s)
    triple = create_meets_relational(g)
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
        elif s[0] == "Before(A,B)":
            context1 = format_after_relation(b, a)
        elif s[0] == "Before(B,A)":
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
        elif s[1] == "Before(C,B)":
            context2 = format_after_relation(b, c)
        elif s[1] == "Before(B,C)":
            context2 = format_after_relation(c, b)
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
            
        if s[2] == "Meets(A,C)":
            task = generate_metby_prompt(c, a)
        elif s[2] == "Meets(C,A)":
            task = generate_metby_prompt(a, c)

    prompt = context + " " + task
    return prompt

def get_counterfactual(g):
    b_candidates = []
    x = random.randint(1,36)
    if 1 <= x <= 6:
        #After(C,A)
        ca = after_query_randompair(g)
        c = ca[0]
        a = ca[1]
    elif x == 7:
        #Equals(A,C)
        ac = equals_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif 8 <= x <= 10: 
        #Finishes(A,C)
        ac = finishes_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif 11 <= x <= 13:
        #Finishes(C,A)
        ca = finishes_query_randompair(g)
        c = ca[0]
        a = ca[1]
    elif 14 <= x <= 17:
        return None
        #Meets(A,C)
        #ac = meets_query_randompair()
        #a = ac[0]
        #c = ac[1]
    elif 18 <= x <= 21:
        return None
        #Meets(C,A)
        #ca = meets_query_randompair()
        #c = ca[0]
        #a = ca[1]
    elif 22 <= x <= 25: 
        #Overlaps(A,C)
        ac = overlaps_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif x == 26 or x == 27:
        #Overlaps(C,A)
        ca = overlaps_query_randompair(g)
        c = ca[0]
        a = ca[1]
    elif x == 28 or x == 29: 
        #Starts(A,C)
        ac = starts_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif x == 30:
        #Starts(C,A)
        ca = starts_query_randompair(g)
        c = ca[0]
        a = ca[1]
    elif 31 <= x <= 33: 
        #During(A,C)
        ac = during_query_randompair(g)
        a = ac[0]
        c = ac[1]
    elif 34 <= x <= 36:
        #During(C,A)
        ca = during_query_randompair(g)
        c = ca[0]
        a = ca[1]
        
    # After

    # x=1 for Meets(A,B) ^ During(C,B) -> After(C,A)
    if x == 1:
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

     # x=2 for During(A,B) ^ Meets(B,C) -> After(C,A)
    elif x == 2:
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

    # x=3 for Meets(A,B) ^ Overlaps(B,C) -> After(C,A)
    elif x == 3:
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

    # x=4 for After(B,A) ^ Starts(B,C) -> After(C,A)
    elif x == 4:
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

    # x=5 for Equals(A,B) ^ After(C,B) -> After(C,A)
    elif x == 5:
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

    # x=6 for Finishes(B,A) ^ After(C,B) -> After(C,A)
    elif x == 6:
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

    # Equals
    
    # x=7 for Equals(B,A) ^ Equals(C,B) -> Equals(A,C)
    if x == 7:
        #Gets all B that satisfy Equals(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{a}'))):
            b_candidates.append(s)
            #r1 = 'http://www.w3.org/2006/time#intervalAfter'
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{i}'))) in g:
                b = i
                #r2 = 'http://www.w3.org/2006/time#intervalAfter'
                s = ("Equals(B,A)", "Equals(C,B)", "Equals(A,C)")
                return (a, b, c, s)
            else:
                continue

    # Finishes

    # x = [8,10] -> Finishes(A,C)
    
    # x=8 for Equals(A,B) ^ Finishes(B,C) -> Finishes(A,C)
    if x == 8: 
        #Gets all B that satisfy Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Equals(A,B)", "Finishes(B,C)", "Finishes(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=9 for Finishes(A,B) ^ Equals(B,C) -> Finishes(A,C)
    if x == 9: 
        #Gets all B that satisfy Finishes(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(A,B)", "Equals(B,C)", "Finishes(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=10 for Finishes(A,B) ^ Finishes(B,C) -> Finishes(A,C)
    if x == 10: 
        #Gets all B that satisfy Finishes(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(A,B)", "Finishes(B,C)", "Finishes(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x = [11,13] -> Finishes(C,A)

    # x=11 for Finishes(B,A) ^ Equals(B,C) -> Finishes(C,A)
    if x == 11: 
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(B,A)", "Equals(B,C)", "Finishes(C,A)")
                return (a, b, c, s)
            else:
                continue


    # x=12 for Equals(A,B) ^ Finishes(C,B) -> Finishes(C,A)
    if x == 12: 
        #Gets all B that satisfy Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Equals(B,A)","Finishes(C,B)","Finishes(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=13 for Finishes(B,A) ^ Finishes(C,B) -> Finishes(C,A)
    if x == 13:
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Finishes(B,A)","Finishes(C,B)","Finishes(C,A)")
                return (a, b, c, s)
            else:
                continue

    # Meets

    # x = [14,18] -> Meets(A,C)

    # x=14 for Meets(A,B) ^ Starts(B,C) -> Meets(A,C)
    if x == 14: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(A,B)", "Starts(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=15 for Meets(A,B) ^ Starts(C,B) -> Meets(A,C)
    if x == 15: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(A,B)", "Starts(C,B)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=16 for Meets(A,B) ^ Equals(B,C) -> Meets(A,C)
    if x == 16: 
        #Gets all B that satisfy Meets(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(A,B)", "Equals(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=17 for Finishes(B,A) ^ Meets(B,C) -> Meets(A,C)
    if x == 17: 
        #Gets all B that satisfy Finishes(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Meets(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(B,A)", "Meets(B,C)", "Meets(A,C)")
                return (a, b, c, s)
            else:
                continue
  

    # x = [18,21] -> Meets(C,A)

   # x=18 for Meets(B,A) ^ Finishes(B,C) -> Meets(C,A)
    if x == 18: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(B,A)","Finishes(B,C)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=19 for Meets(B,A) ^ Finishes(C,B) -> Meets(C,A)
    if x == 19: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Meets(B,A)", "Finishes(C,B)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=20 for Meets(B,A) ^ Equals(B,C) -> Meets(C,A)
    if x == 20: 
        #Gets all B that satisfy Meets(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Meets(B,A)","Equals(B,C)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=21 for Starts(B,A) ^ Meets(C,B) -> Meets(C,A)
    if x == 21:
        #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Meets(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalMeets'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(B,A)","Meets(C,B)", "Meets(C,A)")
                return (a, b, c, s)
            else:
                continue       

    # Overlaps
    
    # x = [22,25] -> Overlaps(A,C)

    # x=22 for Equals(A,B) ^ Overlaps(B,C) -> Overlaps(A,C)
    if x == 22: 
        #Gets all B that satisfy Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Equals(A,B)", "Overlaps(B,C)", "Overlaps(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=23 for Overlaps(A,B) ^ Equals(C,B) -> Overlaps(A,C)
    if x == 23: 
        #Gets all B that satisfy Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Overlaps(A,B)", "Equals(C,B)", "Overlaps(A,C)")
                return (a, b, c, s)
            else:
                continue

     # x=24 for Overlaps(A,B) ^ Starts(B,C) -> Overlaps(A,C)
    if x == 24: 
        #Gets all B that satisfy Overlaps(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
         #Check any B satisfies Starts(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Overlaps(A,B)", "Starts(B,C)", "Overlaps(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x = 25 Equals(B,A)	^ Overlaps(B,C)	-> Overlaps(A,C)
    if x == 25:
        #Gets all B that satisfy Equals(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Equals(A,B)", "Overlaps(B,C)", "Overlaps(A,C)")
                return (a, b, c, s)
            else:
                continue

  
    # x = [26,27] -> Overlaps(C,A)

    # x=26 Starts(A,B) ^ Overlaps(C,B) -> Overlaps(C,A)
    if x == 26: 
        #Gets all B that satisfy Starts(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(A,B)","Overlaps(C,B)", "Overlaps(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=27 for Starts(B,A) ^ Overlaps(C,B) -> Overlaps(C,A)
    if x == 27: 
        #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Overlaps(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalOverlaps'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(B,A)", "Overlaps(C,B)", "Overlaps(C,A)")
                return (a, b, c, s)
            else:
                continue

    # Starts

    # x = [28,29] -> Starts(A,C)

    # x=28 for Starts(A,B) ^ Equals(B,C) -> Starts(A,C)
    if x == 28: 
        #Gets all B that satisfy Starts(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Starts(A,B)", "Equals(B,C)", "Starts(A,C)")
                return (a, b, c, s)
            else:
                continue


    # x=29 for Equals(A,B) ^ Starts(B,C) => Starts(A,C)
    if x == 29: 
        #Gets all B that satisfy Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Equals(A,B)", "Starts(B,C)", "Starts(A,C)")
                return (a, b, c, s)
            else:
                continue
    
   
    # x = 30 -> Starts(C,A)

    #x = 30 for Starts(B,A) ^ Equals(B,C) -> Starts(C,A)
    if x == 30:
    #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
       #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Starts(B,A)", "Equals(B,C)", "Starts(C,A)")
                return (a, b, c, s)
            else:
                continue

     # x = [31, 33] for During(A,C)

    # x=31 for During(A,B) ^ During(B,C) -> During(A,C)
    if x == 31: 
        #Gets all B that satisfy During(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies During(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{c}'))) in g:
                b = i
                s = ("During(A,B)", "During(B,C)", "During(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=32 for Finishes(A,B)	^ Starts(B,C) -> During(A,C)
    if x == 32: 
        #Gets all B that satisfy Finishes(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Starts(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Finishes(A,B)", "Starts(B,C)", "During(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x=33 for Equals(A,B) ^ During(B,C)	-> During(A,C)
    if x == 33: 
        #Gets all B that satisfy Equals(A,B)
        for s, p, o in g.triples((URIRef(f'{a}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), None)):
            b_candidates.append(o)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies During(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{c}'))) in g:
                b = i
                s = ("Equals(A,B)", "During(B,C)", "During(A,C)")
                return (a, b, c, s)
            else:
                continue

    # x = [34,36] for During(C,A)

    # x=34 for During(B,A) ^ During(C,B) -> During(C,A)
    if x == 34: 
        #Gets all B that satisfy During(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies During(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{i}'))) in g:
                b = i
                s = ("During(B,A)", "During(C,B)", "During(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=35 for Starts(B,A) ^ Finishes(C,B) -> During(C,A)
    if x == 35: 
         #Gets all B that satisfy Starts(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalStarts'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Finishes(C,B)
        for i in b_candidates:
            if ((URIRef(f'{c}'), URIRef('http://www.w3.org/2006/time#intervalFinishes'), URIRef(f'{i}'))) in g:
                b = i
                s = ("Starts(B,A)","Finishes(C,B)","During(C,A)")
                return (a, b, c, s)
            else:
                continue

    # x=36 for During(B,A) ^ Equals(B,C) ->	During(C,A)
    if x == 36:
        #Gets all B that satisfy During(B,A)
        for s, p, o in g.triples((None, URIRef('http://www.w3.org/2006/time#intervalDuring'), URIRef(f'{a}'))):
            b_candidates.append(s)
        random.shuffle(b_candidates) #shuffle to avoid repetition
        #Check any B satisfies Equals(B,C)
        for i in b_candidates:
            if ((URIRef(f'{i}'), URIRef('http://www.w3.org/2006/time#intervalEquals'), URIRef(f'{c}'))) in g:
                b = i
                s = ("During(B,A)", "Equals(B,C)", "During(C,A)")
                return (a, b, c, s)
            else:
                continue

def generate_counterfactual_prompt(relation:str, kind:str, g, event_names):
    triple = get_counterfactual(g)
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
        elif s[0] == "Before(A,B)":
            context1 = format_after_relation(b, a)
        elif s[0] == "Before(B,A)":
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
        elif s[1] == "Before(C,B)":
            context2 = format_after_relation(b, c)
        elif s[1] == "Before(B,C)":
            context2 = format_after_relation(c, b)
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
        d = random.randint(1,2)
        
        if relation == "meets":
            if d == 1:
                task = generate_meets_prompt(a, c)
            elif d == 2:
                task = generate_meets_prompt(c, a)
        elif relation == "metby":
            if d == 1:
                task = generate_metby_prompt(a, c)
            elif d == 2:
                task = generate_metby_prompt(c, a)

        prompt = context + " " + task
        return prompt

def generate_jsons(g, event_names):
    output_dir_meets = Path(__file__).resolve().parent / "data" / "single" / "possibility" / "meets"
    output_dir_metby = Path(__file__).resolve().parent / "data" / "single" / "possibility" / "metby"

    meets_standard = { "name": "possibility-meets-standard-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "Yes": 0,
            "No": 0
        }
    }
    ]
               }

    while len(meets_standard["examples"])<250:
        prompt = create_meets_modal_prompt("standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 1, "No": 0}}
            meets_standard["examples"].append(sample)

    while len(meets_standard["examples"])<501:
        prompt = generate_counterfactual_prompt("meets", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 0, "No": 1}}
            meets_standard["examples"].append(sample)

    meets_standard["examples"].pop(0)
    random.shuffle(meets_standard["examples"])

    file_path = output_dir_meets / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(meets_standard, f, indent=4, ensure_ascii=False)
    

    meets_abstract = { "name": "possibility-meets-abstract-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "Yes": 0,
            "No": 0
        }
    }
    ]
               }

    while len(meets_abstract["examples"])<250:
        prompt = create_meets_modal_prompt("anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 1, "No": 0}}
            meets_abstract["examples"].append(sample)

    while len(meets_abstract["examples"])<501:
        prompt = generate_counterfactual_prompt("meets", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 0, "No": 1}}
            meets_abstract["examples"].append(sample)

    meets_abstract["examples"].pop(0)
    random.shuffle(meets_abstract["examples"])

    file_path = output_dir_meets / "abstract_task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(meets_abstract, f, indent=4, ensure_ascii=False)

    metby_standard = { "name": "possibility-metby-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "Yes": 0,
            "No": 0
        }
    }
    ]
               }

    while len(metby_standard["examples"])<250:
        prompt = create_metby_modal_prompt("standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 1, "No": 0}}
            metby_standard["examples"].append(sample)

    while len(metby_standard["examples"])<501:
        prompt = generate_counterfactual_prompt("metby", "standard", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 0, "No": 1}}
            metby_standard["examples"].append(sample)

    metby_standard["examples"].pop(0)
    random.shuffle(metby_standard["examples"])

    file_path = output_dir_metby / "task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(metby_standard, f, indent=4, ensure_ascii=False)

    metby_abstract = { "name": "possibility-metby-abstract-test",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": [
    {
        "input":"",
        "target_scores": {
            "Yes": 0,
            "No": 0
        }
    }
    ]
               }

    while len(metby_abstract["examples"])<250:
        prompt = create_metby_modal_prompt("anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 1, "No": 0}}
            metby_abstract["examples"].append(sample)

    while len(metby_abstract["examples"])<501:
        prompt = generate_counterfactual_prompt("metby", "anon", g, event_names)
        if prompt is not None:
            sample = {"input":prompt, "target_scores":{"Yes": 0, "No": 1}}
            metby_abstract["examples"].append(sample)

    metby_abstract["examples"].pop(0)
    random.shuffle(metby_abstract["examples"])

    file_path = output_dir_metby / "abstract_task_test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(metby_abstract, f, indent=4, ensure_ascii=False)

def main():
    parser = argparse.ArgumentParser(description='Create Meets/MetBy tasks from a KG and save as JSON files.')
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