*** Settings ***
Documentation    Fiche Robot du test SYS_SUP_TOME3_961.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_1}    SSS_TOME3_REQ_035
${exigences_cas_1}    ${base_cas_1}, SSS_TOME3_REQ_033
${exigences_cas_4}    SSS_TOME3_REQ_013
${exigences_cas_5}    SSS_TOME3_REQ_057
${exigences_cas_6}    SSS_TOME3_REQ_033

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME3_REQ_116 SSS_TOME3_REQ_072
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Contrôler les journaux

Vérifier l'affichage de l'IHM 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME3_REQ_072
    Lancer le scénario nominal

Couper puis rétablir la liaison 4
    Documentation    @requirements: ${exigences_cas_4}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé

Lancer le scénario nominal 5
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_5}
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 6
    Documentation    @requirements: ${exigences_cas_6}
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME3_REQ_020
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
