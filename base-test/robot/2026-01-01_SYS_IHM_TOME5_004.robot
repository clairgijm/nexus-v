*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME5_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME5_REQ_069,SSS_TOME5_REQ_009
${exigences_cas_2}    SSS_TOME5_REQ_080 SSS_TOME5_REQ_033
${exigences_cas_4}    SSS_TOME5_REQ_058
${exigences_cas_7}    SSS_TOME5_REQ_034
${exigences_cas_9}    SSS_TOME5_REQ_043
${base_cas_10}    SSS_TOME5_REQ_065
${exigences_cas_10}    ${base_cas_10}

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Contrôler les journaux
    Rejouer la séquence opérateur

Contrôler les journaux 2
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: validé
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_TOME5_REQ_055 SSS_TOME5_REQ_138 SSS_TOME5_REQ_043
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 4
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_4} SSS_TOME5_REQ_065
    ...    @comment: cas limite
    Contrôler les journaux
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_TOME5_REQ_014 SSS_TOME5_REQ_110
    ...    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 6
    Documentation    @requirements: SSS_TOME5_REQ_110 SSS_TOME5_REQ_058
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_7}
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_TOME5_REQ_001
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 9
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 10
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_10}
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME5_REQ_038 SSS_TOME5_REQ_034
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 12
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME5_REQ_081
    ...    @writingStatus: brouillon
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 13
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME5_REQ_037
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
