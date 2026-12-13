*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT8_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT9_REQ_109
${exigences_cas_4}    SSS_FCT8_REQ_015
${exigences_cas_5}    SSS_FCT9_REQ_061

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT9_REQ_119
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_FCT9_REQ_104 SSS_FCT9_REQ_109
    ...    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Contrôler les journaux 4
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_4} SSS_FCT9_REQ_104
    ...    @writingStatus: validé
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
