*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME5_001
...    @author: C. Bernard
...    @writingStatus: brouillon
...    @requirements: SSS_TOME5_REQ_089, SSS_TOME5_REQ_078, ${exigences_cas_2}, SSS_TOME5_REQ_082,
...    SSS_TOME5_REQ_100, SSS_TOME5_REQ_137, SSS_TOME5_REQ_085, ${exigences_cas_6},
...    SSS_TOME5_REQ_060, SSS_TOME5_REQ_079, SSS_TOME5_REQ_088, SSS_TOME5_REQ_006,
...    ${exigences_cas_11}, SSS_TOME5_REQ_138
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME5_REQ_089
${exigences_cas_2}    SSS_TOME5_REQ_078
${base_cas_5}    SSS_TOME5_REQ_137
${exigences_cas_5}    ${base_cas_5}, SSS_TOME5_REQ_085
${exigences_cas_6}    SSS_TOME5_REQ_098
${exigences_cas_9}    SSS_TOME5_REQ_085
${exigences_cas_11}    SSS_TOME5_REQ_088

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_1},SSS_TOME5_REQ_078

Rejouer la séquence opérateur 2
    Rejouer la séquence opérateur    requirements=${exigences_cas_2}
    Contrôler les journaux
    Rejouer la séquence opérateur

Provoquer le cas dégradé 3
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME5_REQ_082
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur

Lancer le scénario nominal 4
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME5_REQ_100
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Rejouer la séquence opérateur 5
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}    retries=3
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_6}    retries=3
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 7
    Contrôler les journaux    requirements=SSS_TOME5_REQ_060    timeout=30

Couper puis rétablir la liaison 8
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME5_REQ_079    timeout=30

Couper puis rétablir la liaison 9
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal    requirements=${exigences_cas_9}, SSS_TOME5_REQ_088

Provoquer le cas dégradé 10
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME5_REQ_006    mode=nominal
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 11
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_11}

Provoquer le cas dégradé 12
    Contrôler les journaux    requirements=SSS_TOME5_REQ_138,SSS_TOME5_REQ_060
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
