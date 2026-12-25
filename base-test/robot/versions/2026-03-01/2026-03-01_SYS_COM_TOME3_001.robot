*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME3_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME3_REQ_124, SSS_TOME3_REQ_034, SSS_TOME3_REQ_104, SSS_TOME3_REQ_013

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_1}
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 2
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME3_REQ_080 SSS_TOME3_REQ_057 SSS_TOME3_REQ_113 SSS_TOME3_REQ_124
    ...    @writingStatus: validé
    Contrôler les journaux
    Contrôler les journaux
    Contrôler les journaux

Contrôler les journaux 3
    Documentation    @requirements: SSS_TOME3_REQ_128 SSS_TOME3_REQ_007 SSS_TOME3_REQ_038 SSS_TOME3_REQ_053 SSS_TOME3_REQ_057 SSS_TOME3_REQ_035
    Lancer le scénario nominal

Rejouer la séquence opérateur 4
    Documentation    @requirements: SSS_TOME3_REQ_126 SSS_TOME3_REQ_035 SSS_TOME3_REQ_053
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
