*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT1_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_5}    SSS_FCT2_REQ_111
${exigences_cas_5}    ${base_cas_5}

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT1_REQ_086
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT1_REQ_087
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 3
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT2_REQ_029
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 4
    Documentation    @requirements: SSS_FCT2_REQ_055 SSS_FCT2_REQ_111
    ...    @author: P. Durand
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: SSS_FCT2_REQ_016 SSS_FCT2_REQ_055
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
