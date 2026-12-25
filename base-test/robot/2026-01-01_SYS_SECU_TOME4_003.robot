*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME4_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME4_REQ_018
${exigences_cas_4}    SSS_TOME4_REQ_024
${exigences_cas_7}    SSS_TOME4_REQ_078,SSS_TOME4_REQ_027

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_1} SSS_TOME4_REQ_083
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME4_REQ_027
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME4_REQ_097
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_4}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME4_REQ_131 SSS_TOME4_REQ_018
    ...    @writingStatus: relu
    Contrôler les journaux
    Contrôler les journaux
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Documentation    @requirements: SSS_TOME4_REQ_023
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 7
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_7}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
