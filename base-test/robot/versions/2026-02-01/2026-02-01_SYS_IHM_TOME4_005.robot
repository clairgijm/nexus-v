*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME4_005
...    @author: C. Bernard
...    @writingStatus: en cours
...    @requirements: SSS_TOME4_REQ_036, SSS_TOME4_REQ_035, SSS_TOME4_REQ_118, SSS_TOME4_REQ_025,
...    SSS_TOME4_REQ_136, SSS_TOME4_REQ_014, SSS_TOME4_REQ_015, SSS_TOME4_REQ_048,
...    SSS_TOME4_REQ_120, ${exigences_cas_4}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME4_REQ_048, SSS_TOME4_REQ_015
${exigences_cas_4}    SSS_TOME4_REQ_080,SSS_TOME4_REQ_092,SSS_TOME4_REQ_098,SSS_TOME4_REQ_136,SSS_TOME4_REQ_025,SSS_TOME4_REQ_035

*** Test Cases ***
Lancer le scénario nominal 1
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux
    ...    requirements=SSS_TOME4_REQ_036, SSS_TOME4_REQ_035, SSS_TOME4_REQ_118

Lancer le scénario nominal 2
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME4_REQ_025,SSS_TOME4_REQ_136,SSS_TOME4_REQ_014,SSS_TOME4_REQ_015    timeout=30
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 3
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_3}, SSS_TOME4_REQ_120

Contrôler les journaux 4
    Couper puis rétablir la liaison    requirements=${exigences_cas_4}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
