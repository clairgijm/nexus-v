*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME6_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_TOME6_REQ_095 SSS_TOME6_REQ_026 SSS_TOME6_REQ_041 SSS_TOME6_REQ_131
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME6_REQ_137 SSS_TOME6_REQ_131 SSS_TOME6_REQ_012
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME6_REQ_116 SSS_TOME6_REQ_037
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 4
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_012 SSS_TOME6_REQ_049
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_TOME6_REQ_126 SSS_TOME6_REQ_016 SSS_TOME6_REQ_049
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
