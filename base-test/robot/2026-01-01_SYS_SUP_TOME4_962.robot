*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SUP_TOME4_962
...    @requirements: SSS_TOME4_REQ_028, ${exigences_cas_2}, ${exigences_cas_3}, SSS_TOME4_REQ_097,
...    ${exigences_cas_5}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME4_REQ_100
${exigences_cas_3}    SSS_TOME4_REQ_025
${exigences_cas_5}    SSS_TOME4_REQ_130,SSS_TOME4_REQ_025

*** Test Cases ***
Contrôler les journaux 1
    Lancer le scénario nominal
    Lancer le scénario nominal
    ...    requirements=SSS_TOME4_REQ_028    retries=3

Contrôler les journaux 2
    Contrôler les journaux
    ...    requirements=${exigences_cas_2}
    Lancer le scénario nominal

Provoquer le cas dégradé 3
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=${exigences_cas_3},SSS_TOME4_REQ_028
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
    Rejouer la séquence opérateur    requirements=SSS_TOME4_REQ_097
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 5
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_5}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
