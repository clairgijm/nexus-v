*** Settings ***
Documentation    @title: fiche erronée
...    @requirements: SSS_TOME1_REQ_003, SSS_TOME1_REQ_990
*** Test Cases ***
Cas erroné 1
    Lancer le scénario nominal    requirements=SSS_TOME1_REQ_003,SSS_TOME1_REQ_990
