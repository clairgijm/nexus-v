*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME9_003
...    @author: L. Petit
...    @writingStatus: brouillon
...    @requirements: SSS_TOME9_REQ_112, SSS_TOME9_REQ_046, SSS_TOME9_REQ_047, SSS_TOME9_REQ_148,
...    SSS_TOME9_REQ_120, SSS_TOME9_REQ_147, SSS_TOME9_REQ_014, SSS_TOME9_REQ_002,
...    SSS_TOME9_REQ_145, SSS_TOME9_REQ_124, SSS_TOME9_REQ_057, SSS_TOME9_REQ_082,
...    SSS_TOME9_REQ_032, SSS_TOME9_REQ_001
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME9_REQ_120, SSS_TOME9_REQ_147, SSS_TOME9_REQ_014, SSS_TOME9_REQ_002
${exigences_cas_4}    SSS_TOME9_REQ_082,SSS_TOME9_REQ_032,SSS_TOME9_REQ_001,SSS_TOME9_REQ_002

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Lancer le scénario nominal    requirements=SSS_TOME9_REQ_112,SSS_TOME9_REQ_046,SSS_TOME9_REQ_047,SSS_TOME9_REQ_148    retries=3

Contrôler les journaux 2
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2}

Provoquer le cas dégradé 3
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME9_REQ_145,SSS_TOME9_REQ_124,SSS_TOME9_REQ_057,SSS_TOME9_REQ_147,SSS_TOME9_REQ_148,SSS_TOME9_REQ_112
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 4
    Couper puis rétablir la liaison    requirements=${exigences_cas_4}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
