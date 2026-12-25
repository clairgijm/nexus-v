*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME2_001
...    @author: C. Bernard
...    @writingStatus: validé
...    @comment: repris de la campagne V1
...    @requirements: SSS_TOME2_REQ_021, SSS_TOME2_REQ_116, SSS_TOME2_REQ_117, SSS_TOME2_REQ_102,
...    SSS_TOME2_REQ_035, SSS_TOME2_REQ_089, SSS_TOME2_REQ_090, SSS_TOME2_REQ_083,
...    ${exigences_cas_6}, SSS_TOME2_REQ_129, ${exigences_cas_8}, SSS_TOME2_REQ_049
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME2_REQ_021,SSS_TOME2_REQ_116,SSS_TOME2_REQ_117
${exigences_cas_6}    SSS_TOME2_REQ_039
${exigences_cas_7}    SSS_TOME2_REQ_090
${exigences_cas_8}    SSS_TOME2_REQ_117

*** Test Cases ***
Provoquer le cas dégradé 1
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_1}

Rejouer la séquence opérateur 2
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME2_REQ_102
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 3
    Lancer le scénario nominal
    ...    requirements=SSS_TOME2_REQ_035
    Lancer le scénario nominal
    Contrôler les journaux

Lancer le scénario nominal 4
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME2_REQ_089,SSS_TOME2_REQ_090
    Couper puis rétablir la liaison    ${DELAI}

Rejouer la séquence opérateur 5
    Couper puis rétablir la liaison    requirements=SSS_TOME2_REQ_083

Vérifier l'affichage de l'IHM 6
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_6}    retries=3

Provoquer le cas dégradé 7
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_7}, SSS_TOME2_REQ_129

Rejouer la séquence opérateur 8
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=${exigences_cas_8}
    Contrôler les journaux

Contrôler les journaux 9
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME2_REQ_129

Couper puis rétablir la liaison 10
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME2_REQ_049

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
