*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME3_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME3_REQ_053
${exigences_cas_6}    SSS_TOME3_REQ_034, SSS_TOME3_REQ_038
${exigences_cas_10}    SSS_TOME3_REQ_104
${exigences_cas_12}    SSS_TOME3_REQ_113

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_TOME3_REQ_038
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME3_REQ_007
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux

Provoquer le cas dégradé 3
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_3}
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_TOME3_REQ_057
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 5
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME3_REQ_124 SSS_TOME3_REQ_080
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME3_REQ_080 SSS_TOME3_REQ_035 SSS_TOME3_REQ_126
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Contrôler les journaux 8
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME3_REQ_013
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Lancer le scénario nominal

Couper puis rétablir la liaison 9
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME3_REQ_035
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 10
    Documentation    @requirements: ${exigences_cas_10}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Provoquer le cas dégradé 11
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME3_REQ_126
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
