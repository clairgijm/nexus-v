*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME7_800
...    @author: J. Martin
...    @writingStatus: relu
...    @comment: cas limite
...    @requirements: SSS_TOME7_REQ_073, SSS_TOME7_REQ_103, SSS_TOME8_REQ_058, SSS_TOME8_REQ_131,
...    SSS_TOME8_REQ_039, SSS_TOME8_REQ_046
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME7_REQ_073
${exigences_cas_5}    SSS_TOME8_REQ_039,SSS_TOME8_REQ_046

*** Test Cases ***
Provoquer le cas dégradé 1
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_1}

Lancer le scénario nominal 2
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}
    ...    requirements=SSS_TOME7_REQ_103, SSS_TOME8_REQ_058

Contrôler les journaux 3
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME8_REQ_131
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
    Contrôler les journaux
    ...    requirements=SSS_TOME8_REQ_058    mode=nominal

Rejouer la séquence opérateur 5
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_5}
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 6
    Lancer le scénario nominal    requirements=SSS_TOME8_REQ_046    retries=3

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
