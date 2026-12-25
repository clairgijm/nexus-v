*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME9_800
...    @author: M. Moreau
...    @writingStatus: validé
...    @requirements: SSS_TOME10_REQ_033, SSS_TOME10_REQ_056, SSS_TOME9_REQ_030, SSS_TOME10_REQ_031,
...    ${exigences_cas_5}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME10_REQ_033
${exigences_cas_5}    SSS_TOME10_REQ_028

*** Test Cases ***
Contrôler les journaux 1
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}

Vérifier l'affichage de l'IHM 2
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME10_REQ_056, SSS_TOME10_REQ_033
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 3
    Lancer le scénario nominal    requirements=SSS_TOME9_REQ_030
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 4
    Lancer le scénario nominal    requirements=SSS_TOME10_REQ_031    timeout=30
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 5
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_5},SSS_TOME9_REQ_030

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
