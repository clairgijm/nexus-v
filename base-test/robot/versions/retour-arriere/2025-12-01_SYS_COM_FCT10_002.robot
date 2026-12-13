*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT10_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_FCT10_REQ_085
${exigences_cas_6}    SSS_FCT10_REQ_047
${exigences_cas_7}    SSS_FCT10_REQ_010
${exigences_cas_9}    SSS_FCT10_REQ_023

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux

Contrôler les journaux 2
    Documentation    @requirements: SSS_FCT10_REQ_104
    ...    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_FCT10_REQ_002
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT10_REQ_102 SSS_FCT10_REQ_015 SSS_FCT10_REQ_082
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 5
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT10_REQ_082 SSS_FCT10_REQ_102
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: ${exigences_cas_6}
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 7
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_7}
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_FCT10_REQ_054
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 9
    Documentation    @requirements: ${exigences_cas_9}
    Couper puis rétablir la liaison
    Contrôler les journaux

Provoquer le cas dégradé 10
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT10_REQ_030
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé

Provoquer le cas dégradé 11
    Documentation    @requirements: SSS_FCT10_REQ_015
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
