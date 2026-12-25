*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME1_001
...    @author: M. Moreau
...    @writingStatus: brouillon
...    @comment: repris de la campagne V1
...    @requirements: SSS_TOME1_REQ_133, SSS_TOME1_REQ_110, SSS_TOME1_REQ_130, SSS_TOME1_REQ_003,
...    SSS_TOME1_REQ_091, SSS_TOME1_REQ_035, ${exigences_cas_6}, SSS_TOME1_REQ_067,
...    SSS_TOME1_REQ_056, SSS_TOME1_REQ_101, SSS_TOME1_REQ_134, ${exigences_cas_10},
...    SSS_TOME1_REQ_030
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME1_REQ_130
${exigences_cas_6}    SSS_TOME1_REQ_119
${exigences_cas_7}    SSS_TOME1_REQ_067
${exigences_cas_10}    SSS_TOME1_REQ_008

*** Test Cases ***
Lancer le scénario nominal 1
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME1_REQ_133
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Provoquer le cas dégradé 2
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME1_REQ_110

Couper puis rétablir la liaison 3
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur    requirements=${exigences_cas_3}

Provoquer le cas dégradé 4
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_003    retries=3

Vérifier l'affichage de l'IHM 5
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME1_REQ_091, SSS_TOME1_REQ_035

Vérifier l'affichage de l'IHM 6
    Lancer le scénario nominal    requirements=${exigences_cas_6}
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Lancer le scénario nominal 7
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_7}
    Rejouer la séquence opérateur
    Contrôler les journaux

Provoquer le cas dégradé 8
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_056

Vérifier l'affichage de l'IHM 9
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME1_REQ_101,SSS_TOME1_REQ_134,SSS_TOME1_REQ_056
    Provoquer le cas dégradé
    Contrôler les journaux

Contrôler les journaux 10
    Contrôler les journaux
    ...    requirements=${exigences_cas_10}

Provoquer le cas dégradé 11
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME1_REQ_134,SSS_TOME1_REQ_091    timeout=30

Lancer le scénario nominal 12
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME1_REQ_030
    Contrôler les journaux

Vérifier l'affichage de l'IHM 13
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_035

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
