# makes `project_file_extractor/tests` a package so plain pytest puts the
# `project_file_extractor/` directory on sys.path and the flat imports
# (`from file_extractor import ...`, `from config import Config`) resolve.
