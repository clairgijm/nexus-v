*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME1_800
...    @author: P. Durand
...    @writingStatus: validé
...    @requirements: SSS_TOME2_REQ_008, SSS_TOME2_REQ_140, SSS_TOME1_REQ_002, SSS_TOME2_REQ_070
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME1_REQ_002

*** Test Cases ***
Couper puis rétablir la liaison 1
    Lancer le scénario nominal    requirements=SSS_TOME2_REQ_008,SSS_TOME2_REQ_140,SSS_TOME1_REQ_002

Vérifier l'affichage de l'IHM 2
    Contrôler les journaux    requirements=${exigences_cas_2}, SSS_TOME2_REQ_070    mode=nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
