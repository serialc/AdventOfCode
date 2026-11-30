# Tips

## Create animated gifs
Use terminal:

    convert -delay 10 -loop 0 *.png anim.gif

The 0 means infinite.

## Create all day folders

Starting a new year?  
Create all the directories for each day with:

    mkdir day{01..25}

## Using VE

Using virtual environment and packages.

### Create the VE

    python -m venv venv

### Activate VE

    . venv/bin/activate

### Install local active project

    pip install -e [path to local package to install]

### Install dependencies not present in VE

    pip install numpy pillow

### Deactivate VE

    deactivate
