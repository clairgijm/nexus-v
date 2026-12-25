*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME6_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME6_REQ_011
${exigences_cas_2}    SSS_TOME6_REQ_128
${exigences_cas_5}    SSS_TOME6_REQ_031
${exigences_cas_8}    SSS_TOME6_REQ_119
${exigences_cas_9}    SSS_TOME6_REQ_101

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    Provoquer le cas dégradé
    Contrôler les journaux
    Lancer le scénario nominal

Lancer le scénario nominal 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_2} SSS_TOME6_REQ_046
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 3
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_072 SSS_TOME6_REQ_001
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_TOME6_REQ_086
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Lancer le scénario nominal 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME6_REQ_037
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur

Contrôler les journaux 7
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME6_REQ_001
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 8
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}

Lancer le scénario nominal 9
    Documentation    @requirements: ${exigences_cas_9} SSS_TOME6_REQ_037
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Contrôler les journaux 10
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_046
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
