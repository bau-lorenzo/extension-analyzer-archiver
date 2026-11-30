import os
import pytest
import argparse 
from pathlib import Path
from project import extension
from project import valid_input
from project import create_archive
from project import valid_path
 
def test_extension():
    path = Path("CS50P.pdf")
    assert extension(path) == ".pdf"
    path = Path("Sea.jpeg") 
    assert extension(path) == ".jpeg"
    path = Path("Bach.mp3") 
    assert extension(path) == ".mp3"
    path = Path("README") 
    assert extension(path) == "no_extension"
    
def test_valid_input():
    decoder = {"B": ('Documents', None), "B1": ('Documents','.pdf')}
    
    choice = ["B"]
    assert valid_input(choice, decoder) == True
    choice = ["B1"]
    assert valid_input(choice, decoder) == True
    choice = ["b"]
    assert valid_input(choice, decoder) == False
    choice = ["1B"]
    assert valid_input(choice, decoder) == False
    choice = ["C"]
    assert valid_input(choice, decoder) == False
    choice = [".pdf"]
    assert valid_input(choice, decoder) == False
    choice = ["Documents"]
    assert valid_input(choice, decoder) == False
    
def test_create_archive(tmp_path):
    
    d = tmp_path / "archive.zip"
    p = tmp_path/ "hello.txt"
    CONTENT= "Ciao mondo"
    p.write_text(CONTENT, encoding="utf-8")
    create_archive({'Documents': [('hello.txt',p)]},d)
    assert os.path.exists( d ) 
   
def test_valid_path(tmp_path):
    
    assert valid_path(tmp_path) == tmp_path.resolve()
    
    d = tmp_path /"test.txt" 
    d.write_text(" ") 
    assert valid_path(d) == d.resolve() 
    
    with pytest.raises(argparse.ArgumentTypeError):
        valid_path(tmp_path / "file not found")
    
   
     
    
    