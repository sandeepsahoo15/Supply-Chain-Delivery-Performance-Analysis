# Stage 2: Dataset understanding

- [data_dictionary.md](data_dictionary.md): the tables, how they connect, the definitions and the cleaning rules.
- [clean_olist.py](clean_olist.py): turns the raw Kaggle files into five cleaned tables.

The cleaned tables are not stored here. To create them, put the raw files in `data/` and run this from the main project folder:

```bash
python 02-dataset-understanding/clean_olist.py data 02-dataset-understanding/cleaned
```
