*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME10_002
...    @author: J. Martin
...    @writingStatus: relu
...    @requirements: ${exigences_cas_1}, SSS_TOME10_REQ_094, SSS_TOME10_REQ_102, SSS_TOME10_REQ_037,
...    SSS_TOME10_REQ_078, SSS_TOME10_REQ_039, SSS_TOME10_REQ_056, SSS_TOME10_REQ_022,
...    SSS_TOME10_REQ_029, SSS_TOME10_REQ_013
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME10_REQ_024,SSS_TOME10_REQ_039
${exigences_cas_4}    SSS_TOME10_REQ_022, SSS_TOME10_REQ_029

*** Test Cases ***
Lancer le scénario nominal 1
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux
    ...    requirements=${exigences_cas_1}    retries=3

Provoquer le cas dégradé 2
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME10_REQ_094,SSS_TOME10_REQ_102

Provoquer le cas dégradé 3
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    requirements=SSS_TOME10_REQ_037,SSS_TOME10_REQ_078,SSS_TOME10_REQ_094,SSS_TOME10_REQ_039,SSS_TOME10_REQ_056    timeout=30

Vérifier l'affichage de l'IHM 4
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_4}

Rejouer la séquence opérateur 5
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME10_REQ_056,SSS_TOME10_REQ_013

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
