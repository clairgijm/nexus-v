*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME4_002
...    @requirements: SSS_TOME4_REQ_075, ${exigences_cas_2}, SSS_TOME4_REQ_103, SSS_TOME4_REQ_066,
...    SSS_TOME4_REQ_013, SSS_TOME4_REQ_058, SSS_TOME4_REQ_135, SSS_TOME4_REQ_051,
...    SSS_TOME4_REQ_016, SSS_TOME4_REQ_028, SSS_TOME4_REQ_133
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME4_REQ_075
${exigences_cas_2}    SSS_TOME4_REQ_042, SSS_TOME4_REQ_058
${exigences_cas_8}    SSS_TOME4_REQ_051,SSS_TOME4_REQ_103
${exigences_cas_10}    SSS_TOME4_REQ_028
${exigences_cas_11}    SSS_TOME4_REQ_133

*** Test Cases ***
Provoquer le cas dégradé 1
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    requirements=${exigences_cas_1}
    Contrôler les journaux

Rejouer la séquence opérateur 2
    Provoquer le cas dégradé    ${DELAI}    requirements=${exigences_cas_2}
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME4_REQ_103
    Lancer le scénario nominal

Provoquer le cas dégradé 4
    Lancer le scénario nominal
    ...    requirements=SSS_TOME4_REQ_066

Vérifier l'affichage de l'IHM 5
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME4_REQ_013
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 6
    Rejouer la séquence opérateur    requirements=SSS_TOME4_REQ_058    timeout=30
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME4_REQ_135,SSS_TOME4_REQ_013

Vérifier l'affichage de l'IHM 8
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_8}
    Couper puis rétablir la liaison

Lancer le scénario nominal 9
    Couper puis rétablir la liaison
    Contrôler les journaux
    ...    requirements=SSS_TOME4_REQ_016    retries=3

Provoquer le cas dégradé 10
    Contrôler les journaux    ${DELAI}
    ...    requirements=${exigences_cas_10}    mode=nominal
    Provoquer le cas dégradé

Rejouer la séquence opérateur 11
    Couper puis rétablir la liaison    requirements=${exigences_cas_11}    retries=3

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
