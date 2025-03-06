# PLdb: An interactive Porous Liquid database

PLdb is a locally-hosted database on porous liquids which can be interacted with via a locally-hosted webapp.

## Installation and usage
In terminal, run the following:

conda create -n myenv python=3.13

conda activate myenv

pip install -r requirements.txt

python main.py

nb. this has only been tested on a Windows system in git bash terminal

After running main.py, to view the webapp, visit: http://localhost:8000/

nb. this has only been tested in Chrome on a Windows system

## Data sources
The database has been populated via a GPT-4o-based data extraction workflow (see https://github.com/laura-ellington/MsciProject), from 49 manually curated papers on porous liquids published between 2021-2023.

## Packages
The web framework is built on FastAPI and uses uvicorn as an ASGI web server.

The database uses SQLModel as an Obejct Relational Mapper, and alembic for migration management.

jinja2 is used for HTML templating, pandas for data manipulation, and python-multipart for form processing.

Authentication has not yet been implemented but would use PyJWT, bcrypt and passlib.

## Vision
Eventually, the plan is for the database and webapp to be hosted on a server and accessible from other machines, with access level depending upon authentication.

## Acknowledgements
This database was developed by Laura Ellington, Dr Austin Mroz and Prof Kim Jelfs of Imperial College London.
The webapp structure is based on the following template: https://github.com/creepykedi/Fastapi-jewels-tutorial

## License
We release this software under the conditions of the MIT license.


