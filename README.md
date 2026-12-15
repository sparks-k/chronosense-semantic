## 1. Installing Owlready2 and rdflib

This guide assumes Python>=3.13 is installed. To utilize knowledge graph reasoning, Java>=23 is required. You can run the following command to install Owlready2 (https://owlready2.readthedocs.io/en/v0.49/) and rdflib (https://rdflib.readthedocs.io/en/stable/):

```bash
pip install -r requirements.txt
```

## 2. Datasets

Test and training datasets are located in the data directory. Sub-directories exist for each task category (years, necessity, possibility). Further sub-directories exist for each relation type, and store test and training data for both the standard and abstract test sets.

## 3. Generating a knowledge graph from a JSON object

A small knowledge graph (text_kg.xml) built on the OWL-Time ontology is provided as an example. Owlready2 was used to generate this KG from a JSON object of example data (test_data.json). Both the KG and the JSON file can be found in the code/kg sub-directory. The generate_kg.py script is written to work with JSON objects consisting of key:value pairs of a string and an integer array, for example:

```json
{
    "Event One": [2024, 2025],
    "Event Two": [1812, 1901]
}
```

By default, running the generate_kg.py script will re-generate the example knowledge graph from test_data.json. To do so, run the following command:

```bash
python generate_kg.py
```

Users can generate their own KG from any JSON data that follows the key:value format outlined above, by specifying the file or filepath using the --data arg at runtime, for example:

```bash
python generate_kg.py --data yourfile.json
```

Note that for the knowledge graph to build correctly in Owlready2, event name strings will be stripped of whitespace. Non-stripped event names are used in the next step to generate prompts. By default, the event_names_test.json file stores this information alongside test_kg.xml for use when generating datasets. If you specify your own data for the KG, a corresponding JSON object will be generated for you of the format:

```json
{
    "Event Name": "EventName"
}
```

In summary, passing the example yourfile.json as the --data arg will output yourfile_kg.xml and yourfile_names.json (saved by default to the code/kg directory).

 ## 4. Generating task sets from a knowledge graph

Code to generate tasksets is divided according to task type and relation/inverse pairs (e.g., After/Before). Datasets for both abstract and standard settings are generated. For instance, running the following command will return 4 task sets in the After/Before years-based reasoning category (after_task_years.json, after_task_years_abstract.json, before_task_years.json, before_task_years_abstract.json):

```bash
python years_after_before.py
```

By default, this build uses the event_names_test.json and test_kg.xml files as the basis for dataset generation. If you used your own data to build the KG, you can specify the KG and the file containing its event names at runtime using the --kg and --event_names args:

```bash
python years_after_before.py --kg yourfile_kg.xml --event_names yourfile_names.json
```
