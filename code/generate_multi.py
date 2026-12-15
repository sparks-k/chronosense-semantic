# Script to generate multi-relational tests
import random
import argparse
import json
from pathlib import Path
from itertools import chain

#def load_data(type:str)->list[dict]:

def get_samples(type:str, setting:str, per_task:int, split:str, remainder:int)->list[dict]:
# Per task = half/13 rounded; total number of samples needed for each relation type, same number for both positive and negative
# Per task is for each split; so if 19 are needed, that means 19 for positive and negative per relation
# Remainder = half - (per task * 13); deficit of samples when every relation type has been equally represented
    base_dir = Path(__file__).resolve().parent.parent
    if setting == "abstract":
        setting = "abstract_"
    elif setting == "standard":
        setting = ""

    # Load datasets into Python dicts
    after = json.load(open(f'{base_dir}/data/single/{type}/after/{setting}task_{split}.json'))
    before = json.load(open(f'{base_dir}/data/single/{type}/before/{setting}task_{split}.json'))
    during = json.load(open(f'{base_dir}/data/single/{type}/during/{setting}task_{split}.json'))
    contains = json.load(open(f'{base_dir}/data/single/{type}/contains/{setting}task_{split}.json'))
    equals = json.load(open(f'{base_dir}/data/single/{type}/equals/{setting}task_{split}.json'))
    finishes = json.load(open(f'{base_dir}/data/single/{type}/finishes/{setting}task_{split}.json'))
    finishedby = json.load(open(f'{base_dir}/data/single/{type}/finishedby/{setting}task_{split}.json'))
    meets = json.load(open(f'{base_dir}/data/single/{type}/meets/{setting}task_{split}.json'))
    metby = json.load(open(f'{base_dir}/data/single/{type}/metby/{setting}task_{split}.json'))
    overlaps = json.load(open(f'{base_dir}/data/single/{type}/overlaps/{setting}task_{split}.json'))
    overlappedby = json.load(open(f'{base_dir}/data/single/{type}/overlappedby/{setting}task_{split}.json'))
    starts = json.load(open(f'{base_dir}/data/single/{type}/starts/{setting}task_{split}.json'))
    startedby = json.load(open(f'{base_dir}/data/single/{type}/startedby/{setting}task_{split}.json'))

    datasets = [after, before, during, contains, equals, finishes, finishedby, meets, metby, overlaps, overlappedby, starts, startedby]
    positive_labels = ["True", "Yes"]
    negative_labels = ["False", "No"]
    # Master list of list of input:label dictionaries for use as samples
    positive_samples_complete = []
    negative_samples_complete = []
    # Master list of list of input:label nested dictionaries for remainder candidates
    positive_candidates_complete = []
    negative_candidates_complete = []

    # Loop for each relation type; controlled by total number of samples for each task type 
    for i in datasets:
        # Temporary arrays for per relational data
        used_indices = set()
        positive_samples = []
        negative_samples = []
        positive_candidates = []
        negative_candidates = []
        # We stop when the max number of required tasks is met for the relation (combined pos and neg)
        while (len(positive_samples) + len(negative_samples)) < (per_task*2):
            # Pick a random index variable
            j = random.randrange(len(i["examples"]))
            # Preclude duplicate entries by discarding used indices
            if j not in used_indices:
                used_indices.add(j)
                for (k, v) in i["examples"][j]["target_scores"].items():
                    if k in positive_labels and v == 1:
                        # Control to stop adding new entries when one half of the split has been populated
                        if len(positive_samples) < per_task:
                            positive_samples.append(i["examples"][j])
                    elif k in negative_labels and v == 1: 
                        if len(negative_samples) < per_task:
                            negative_samples.append(i["examples"][j])

        # Get candidates for remainder samples per relation type
        if remainder > 0:
            while len(positive_candidates) < remainder or len(negative_candidates) < remainder:
            # Pick a random index variable
                j = random.randrange(len(i["examples"]))
                # Preclude duplicate entries by discarding used indices
                if j not in used_indices:
                    used_indices.add(j)
                    for (k, v) in i["examples"][j]["target_scores"].items():
                        if k in positive_labels and v == 1:
                            # Make sure there are an equal no. of candidates for positive and negative samples
                            if len(positive_candidates) < remainder:
                                positive_candidates.append(i["examples"][j])
                        elif k in negative_labels and v == 1:  
                            if len(negative_candidates) < remainder:
                                negative_candidates.append(i["examples"][j])

        # Add the lists of actual samples and candidate samples to the master lists
        positive_samples_complete.append(positive_samples)
        negative_samples_complete.append(negative_samples)
        positive_candidates_complete.append(positive_candidates)
        negative_candidates_complete.append(negative_candidates)

    # Collapse into one list
    total_samples = list(chain.from_iterable(positive_samples_complete + negative_samples_complete))

    # Choose the candidates
    total_candidates = []
    positive_candidates_complete = [item for sublist in positive_candidates_complete for item in sublist]
    random.shuffle(positive_candidates_complete)
    k = 0
    while k < remainder:
        total_candidates.append(positive_candidates_complete[k])
        k = k + 1
    negative_candidates_complete = [item for sublist in negative_candidates_complete for item in sublist]
    random.shuffle(negative_candidates_complete)
    k = 0
    while k < remainder:
        total_candidates.append(negative_candidates_complete[k])
        k = k + 1
    # Add to total list
    total_samples = total_samples + total_candidates
    random.shuffle(total_samples)
    print(total_samples)
    print(len(total_samples))

    return total_samples
    

def generate_tasks(type: str, setting:str, size:int, split:str)->dict:
    # Split the dataset evenly per relation for positive and negative splits
    # e.g. 500/2 = 250
    half = size/2
    # Calculate the number of positive samples and negative samples needed per task for all 13 relations, rounded to an integer
    # e.g. 250/13 = 19 (rounded down by .23)
    per_task = int(round(half/13))
    # This will return an uneven number, so we need to fill the remaining spots for positive and negative sets
    # e.g. 250 - (19*23) = 247 -> remainder 3
    remainder = half - (per_task*13)

    # Send number of pos/neg tasks per relation needed to sampling function with relevant parameters
    # Returns the entire mix of samples with remainder merged in as a dictionary "examples"; just need to fill out here
    examples = get_samples(type, setting, per_task, split, remainder)

    sample_data = {
    "name": f"{type}-{setting}-{split}",
    "description": "This task is to evaluate LLM capabilities on reasoning with time.",
    "keywords": [
        "time",
        "reasoning"
    ],
    "examples": examples
    }

    return sample_data
    

def validate_input(type, size, setting, split)->bool:
    example = "A valid input would be: years 1000 standard test."
    # Validate type
    if type not in ["years", "possibility", "necessity"]:
           print("Valid task types: years, possibility, necessity. Please try again.")
           print(example)
           return False
    # Validate split
    if split not in ["test", "train"]:
          print("You must specify either test or train. Please try again.")
          print(example)
          return False
    # Validate setting
    if setting not in ["abstract", "standard"]:
           print("Valid settings: abstract, standard. Please try again.")
           print(example)
           return False
    # Validate size
    if type(size) == int:
        if type(size/2) == float:
                print("Size parameter must be an even integer. Please try again.")
                print(example)
                return False
        if split == "test":
            if size > 6500:
                print("The size you've requested exceeds the sampleable test data. Max size = 6500. Please try again.")
                return False
        if split == "train":
            if size > 52000:
                print("The size you've requested exceeds the sampleable training data. Max size = 52,000. Please try again.")
                return False
    else: 
        print("Size parameter must be an even integer.")
        print(example)
        return False
    # If all valid then return True to master function
    return True

def main():
    sample_data = generate_tasks("necessity", "standard", 4000, "train")
    with open("necessity_abstract_train.json", "w", encoding="utf-8") as f:
        json.dump(sample_data, f, indent=4, ensure_ascii=False)

main()



