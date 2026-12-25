*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME3_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME3_REQ_059,SSS_TOME3_REQ_002
${exigences_cas_2}    SSS_TOME3_REQ_107
${exigences_cas_6}    SSS_TOME3_REQ_098
${exigences_cas_7}    SSS_TOME3_REQ_033
${exigences_cas_8}    SSS_TOME3_REQ_072
${base_cas_9}    SSS_TOME3_REQ_024
${exigences_cas_9}    ${base_cas_9}
${exigences_cas_16}    SSS_TOME3_REQ_104

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    Contrôler les journaux

Couper puis rétablir la liaison 2
    Documentation    @requirements: ${exigences_cas_2} SSS_TOME3_REQ_033
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME3_REQ_018
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME3_REQ_002
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    Provoquer le cas dégradé    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME3_REQ_111 SSS_TOME3_REQ_104
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_6}
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_7} SSS_TOME3_REQ_072
    Contrôler les journaux

Contrôler les journaux 8
    Documentation    @requirements: ${exigences_cas_8}
    Contrôler les journaux

Lancer le scénario nominal 9
    Documentation    @requirements: ${exigences_cas_9}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 10
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME3_REQ_006
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 11
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME3_REQ_013 SSS_TOME3_REQ_059
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 12
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME3_REQ_086
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Contrôler les journaux

Rejouer la séquence opérateur 13
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME3_REQ_023
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 14
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME3_REQ_106
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 15
    Documentation    @requirements: SSS_TOME3_REQ_096
    Lancer le scénario nominal
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 16
    Documentation    @requirements: ${exigences_cas_16}
    ...    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
