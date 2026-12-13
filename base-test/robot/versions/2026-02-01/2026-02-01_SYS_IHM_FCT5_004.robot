*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT5_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_1}    SSS_FCT5_REQ_041
${exigences_cas_1}    ${base_cas_1}
${exigences_cas_2}    SSS_FCT5_REQ_089
${exigences_cas_5}    SSS_FCT5_REQ_087
${exigences_cas_12}    SSS_FCT5_REQ_037

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_1}
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_2}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_FCT5_REQ_073 SSS_FCT5_REQ_099
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_FCT5_REQ_033 SSS_FCT5_REQ_050
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @requirements: ${exigences_cas_5}
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 6
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT5_REQ_115
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 7
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT5_REQ_050
    Contrôler les journaux

Couper puis rétablir la liaison 8
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT5_REQ_109 SSS_FCT5_REQ_013
    ...    @writingStatus: validé
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Contrôler les journaux 9
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT5_REQ_035 SSS_FCT5_REQ_087
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 10
    Documentation    @requirements: SSS_FCT5_REQ_099
    ...    @author: P. Durand
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 11
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT5_REQ_013
    Contrôler les journaux

Couper puis rétablir la liaison 12
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_12}
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 13
    Documentation    @requirements: SSS_FCT5_REQ_052
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
