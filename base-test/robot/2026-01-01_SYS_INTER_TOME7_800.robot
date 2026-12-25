*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME7_800
...    @author: P. Durand
...    @writingStatus: en cours
...    @requirements: SSS_TOME8_REQ_046, SSS_TOME8_REQ_058, ${exigences_cas_2}, SSS_TOME8_REQ_039,
...    SSS_TOME7_REQ_073, SSS_TOME7_REQ_103
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME8_REQ_046,SSS_TOME8_REQ_058
${exigences_cas_2}    SSS_TOME7_REQ_073
${exigences_cas_3}    SSS_TOME8_REQ_039
${exigences_cas_5}    SSS_TOME8_REQ_058

*** Test Cases ***
Provoquer le cas dégradé 1
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_1}

Lancer le scénario nominal 2
    Lancer le scénario nominal    requirements=${exigences_cas_2}

Provoquer le cas dégradé 3
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_3}, SSS_TOME7_REQ_073

Couper puis rétablir la liaison 4
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME7_REQ_103
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 5
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_5}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
