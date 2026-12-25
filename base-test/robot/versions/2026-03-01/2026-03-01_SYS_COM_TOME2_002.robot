*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME2_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_4}    SSS_TOME2_REQ_052
${exigences_cas_8}    SSS_TOME2_REQ_072,SSS_TOME2_REQ_097
${exigences_cas_9}    SSS_TOME2_REQ_031
${exigences_cas_10}    SSS_TOME2_REQ_110

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME2_REQ_143
    ...    @writingStatus: validé
    Contrôler les journaux

Rejouer la séquence opérateur 2
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME2_REQ_097
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Contrôler les journaux
    Contrôler les journaux

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME2_REQ_090 SSS_TOME2_REQ_121
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 4
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 5
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME2_REQ_121 SSS_TOME2_REQ_019
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux

Rejouer la séquence opérateur 6
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME2_REQ_019
    Contrôler les journaux
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
    Documentation    @requirements: SSS_TOME2_REQ_038
    Lancer le scénario nominal

Contrôler les journaux 8
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Provoquer le cas dégradé

Lancer le scénario nominal 9
    Documentation    @requirements: ${exigences_cas_9}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    Provoquer le cas dégradé
    Contrôler les journaux

Rejouer la séquence opérateur 11
    Documentation    @requirements: SSS_TOME2_REQ_032
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
