*** Settings ***
Documentation    @title: fiche erronée
...    @requirements: SSS_TOME1_REQ_003
*** Test Cases ***
Cas erroné 1
    Lancer le scénario nominal    requirements=SSS_TOME1_REQ_003
    Contrôler les journaux
    ...    requirements=SSS_TOME1_REQ_005    timeout=30
