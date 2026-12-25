*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME9_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME9_REQ_088
${exigences_cas_2}    SSS_TOME9_REQ_067
${exigences_cas_3}    SSS_TOME9_REQ_075
${exigences_cas_5}    SSS_TOME9_REQ_052
${exigences_cas_7}    SSS_TOME9_REQ_087
${exigences_cas_8}    SSS_TOME9_REQ_092 SSS_TOME9_REQ_072 SSS_TOME9_REQ_067
${exigences_cas_12}    SSS_TOME9_REQ_072

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @requirements: ${exigences_cas_2}
    Contrôler les journaux
    Provoquer le cas dégradé

Rejouer la séquence opérateur 3
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME9_REQ_081 SSS_TOME9_REQ_042
    ...    @writingStatus: brouillon
    Lancer le scénario nominal
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 5
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: relu
    Contrôler les journaux
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME9_REQ_077 SSS_TOME9_REQ_081
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_7}
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 8
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_8}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: SSS_TOME9_REQ_042
    Contrôler les journaux
    Contrôler les journaux
    Couper puis rétablir la liaison

Provoquer le cas dégradé 10
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME9_REQ_009
    Contrôler les journaux
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Documentation    @requirements: SSS_TOME9_REQ_063
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
