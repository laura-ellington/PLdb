# PLdb: An interactive Porous Liquid database

PLdb is a locally-hosted database on porous liquids which can be interacted with via the locally-hosted webapp in this repo, or online at: https://suprashare.rcs.ic.ac.uk/pldb/

## Installation and usage
You will need [conda](https://docs.conda.io/en/latest/miniconda.html) (Miniconda or Anaconda) and git.

Clone the repository and create the conda environment from `environment.yml`:

```bash
git clone https://github.com/laura-ellington/PLdb.git
cd PLdb
conda env create -f environment.yml
conda activate pldb
```

Then start the webapp from the root of the repository:

```bash
python main.py
```

Once the server is running, open http://localhost:8000/ in your browser to use the webapp. Interactive API documentation is available at http://localhost:8000/docs. Press `Ctrl+C` in the terminal to stop the server.

The database (`database.db`) is included in the repository, so no further setup is needed.

nb. this has been tested on Windows (git bash, Chrome) and macOS.

## Data sources
The database has been populated via a semi-automated data extraction workflow from 170 papers on porous liquids published by April 2025. Code used for the data extraction workflow is available at: https://github.com/laura-ellington/LLM-text-mining

## Packages
The web framework is built on FastAPI and uses uvicorn as an ASGI web server.

The database uses SQLModel as an Obejct Relational Mapper (ORM), and alembic for migration management.

`jinja2` is used for HTML templating, pandas for data manipulation, and python-multipart for form processing.

Authentication of web-app users has not yet been implemented but would use PyJWT, bcrypt and passlib.

## Acknowledgements
This database was developed by Laura Ellington, Piotr Toka, Dr Rebecca Greenaway, Dr Austin Mroz and Prof Kim Jelfs of Imperial College London.

The webapp structure is based on the following template: https://github.com/creepykedi/Fastapi-jewels-tutorial

## License
We release this software under the conditions of the MIT license.


