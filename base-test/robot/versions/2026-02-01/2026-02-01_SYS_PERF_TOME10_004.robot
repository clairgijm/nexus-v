*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME10_004
...    @author: P. Durand
...    @writingStatus: validé
...    @comment: à rejouer après chaque livraison
...    @requirements: SSS_TOME10_REQ_106, SSS_TOME10_REQ_021, SSS_TOME10_REQ_007, ${exigences_cas_2},
...    SSS_TOME10_REQ_031, SSS_TOME10_REQ_108, SSS_TOME10_REQ_013, SSS_TOME10_REQ_076,
...    SSS_TOME10_REQ_095, SSS_TOME10_REQ_012, SSS_TOME10_REQ_099, SSS_TOME10_REQ_018,
...    SSS_TOME10_REQ_040, SSS_TOME10_REQ_092, SSS_TOME10_REQ_036, SSS_TOME10_REQ_062
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME10_REQ_099
${exigences_cas_4}    SSS_TOME10_REQ_095, SSS_TOME10_REQ_012, SSS_TOME10_REQ_099, SSS_TOME10_REQ_007
${exigences_cas_6}    SSS_TOME10_REQ_092, SSS_TOME10_REQ_036
${exigences_cas_7}    SSS_TOME10_REQ_108

*** Test Cases ***
Provoquer le cas dégradé 1
    Contrôler les journaux
    ...    requirements=SSS_TOME10_REQ_106, SSS_TOME10_REQ_021, SSS_TOME10_REQ_007
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Rejouer la séquence opérateur    requirements=${exigences_cas_2}, SSS_TOME10_REQ_031, SSS_TOME10_REQ_108

Rejouer la séquence opérateur 3
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME10_REQ_013,SSS_TOME10_REQ_076
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 4
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_4}
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 5
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME10_REQ_018,SSS_TOME10_REQ_040,SSS_TOME10_REQ_095
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 6
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_6}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_7},SSS_TOME10_REQ_062    mode=nominal
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
