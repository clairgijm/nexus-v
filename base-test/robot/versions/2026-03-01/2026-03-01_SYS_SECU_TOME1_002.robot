*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME1_002
...    @author: P. Durand
...    @writingStatus: en cours
...    @requirements: SSS_TOME1_REQ_128, SSS_TOME1_REQ_127, SSS_TOME1_REQ_082, SSS_TOME1_REQ_086,
...    SSS_TOME1_REQ_135, SSS_TOME1_REQ_117, SSS_TOME1_REQ_071, SSS_TOME1_REQ_131,
...    SSS_TOME1_REQ_089, SSS_TOME1_REQ_048, SSS_TOME1_REQ_100, SSS_TOME1_REQ_077,
...    ${exigences_cas_12}, SSS_TOME1_REQ_042
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME1_REQ_086
${exigences_cas_5}    SSS_TOME1_REQ_127
${exigences_cas_6}    SSS_TOME1_REQ_117
${exigences_cas_7}    SSS_TOME1_REQ_071
${exigences_cas_10}    SSS_TOME1_REQ_100
${exigences_cas_12}    SSS_TOME1_REQ_064
${exigences_cas_13}    SSS_TOME1_REQ_048

*** Test Cases ***
Provoquer le cas dégradé 1
    Couper puis rétablir la liaison    requirements=SSS_TOME1_REQ_128, SSS_TOME1_REQ_127    timeout=30

Rejouer la séquence opérateur 2
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_082
    Contrôler les journaux

Contrôler les journaux 3
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    requirements=${exigences_cas_3}
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 4
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    requirements=SSS_TOME1_REQ_135

Contrôler les journaux 5
    Provoquer le cas dégradé    ${DELAI}    requirements=${exigences_cas_5},SSS_TOME1_REQ_082
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 6
    Lancer le scénario nominal
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_6}
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 7
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_7}

Rejouer la séquence opérateur 8
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    ...    requirements=SSS_TOME1_REQ_131, SSS_TOME1_REQ_086

Lancer le scénario nominal 9
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME1_REQ_089, SSS_TOME1_REQ_048

Provoquer le cas dégradé 10
    Lancer le scénario nominal
    Contrôler les journaux    requirements=${exigences_cas_10}
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 11
    Contrôler les journaux    requirements=SSS_TOME1_REQ_077

Vérifier l'affichage de l'IHM 12
    Provoquer le cas dégradé    requirements=${exigences_cas_12}

Vérifier l'affichage de l'IHM 13
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_13}
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 14
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME1_REQ_042
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
