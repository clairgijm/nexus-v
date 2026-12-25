*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME7_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME7_REQ_098, SSS_TOME7_REQ_110, SSS_TOME7_REQ_043, SSS_TOME7_REQ_034

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_TOME7_REQ_068 SSS_TOME7_REQ_019 SSS_TOME7_REQ_023 SSS_TOME7_REQ_004
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Lancer le scénario nominal 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_2}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @requirements: SSS_TOME7_REQ_034 SSS_TOME7_REQ_030 SSS_TOME7_REQ_062 SSS_TOME7_REQ_098 SSS_TOME7_REQ_023
    Rejouer la séquence opérateur
    Contrôler les journaux
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
