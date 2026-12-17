# ChronoSense-Semantic

## Overview
ChronoSense-Semantic is an extension of the ChronoSense (https://github.com/duyguislakoglu/chronosense) temporal reasoning benchmark. ChronoSense-Semantic introduces two new task categories, Necessity and Possibility, that measure temporal-modal reasoning ability in large language models. It also provides utilities for generating and reasoning over knowledge graphs based on the OWL-Time ontology (https://www.w3.org/TR/owl-time/), as well as natural language reasoning tasks from your own data. See the wiki for instructions on this feature.

Benchmark data can be found within the data directory, and is split into two modules: single-relational and multi-relational. Single-relational task sets are demarcated according to the Allen Relation they measure, while multi-relational task sets combine different relations together to form their set of prompts. Datasets are also hosted at https://huggingface.co/datasets/sparksk/chronosense-semantic. 

This GitHub also provides model outputs from the authors' experiments on the dataset, which can be found in the evaluation directory.

## Citation
@misc{chronosense_semantic,
  title={ChronoSense-Semantic: A Lightweight Temporal Reasoning Benchmark for LLM Evaluation},
  author={Sparks, Katharine and McGillivray, Barbara and Meroño Peñuela, Albert},
  year={2026},
  howpublished={\url{https://github.com/sparks-k/chronosense-semantic}}
}
